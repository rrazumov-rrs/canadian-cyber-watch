/**
 * Canadian Cyber Watch public contact-form endpoint.
 *
 * Required one-time setup:
 * 1. Add CONTACT_RECIPIENT_EMAIL in Project Settings > Script Properties.
 * 2. Run setupContactForm() and approve Sheets + email permissions.
 * 3. Deploy as a web app that executes as the owner and allows anyone to access it.
 *
 * The public endpoint accepts submissions only. It never returns spreadsheet
 * contents or the configured recipient address.
 */

function setupContactForm() {
  var properties = PropertiesService.getScriptProperties();
  var recipient = String(properties.getProperty("CONTACT_RECIPIENT_EMAIL") || "").trim();

  if (!isValidEmail_(recipient)) {
    throw new Error(
      "Before setup, open Project Settings > Script Properties and add CONTACT_RECIPIENT_EMAIL with the inbox address that should receive contact messages."
    );
  }

  var spreadsheetId = properties.getProperty("CONTACT_SPREADSHEET_ID");
  var spreadsheet;

  if (spreadsheetId) {
    spreadsheet = SpreadsheetApp.openById(spreadsheetId);
  } else {
    spreadsheet = SpreadsheetApp.create("Canadian Cyber Watch — Contact messages");
    spreadsheetId = spreadsheet.getId();
    properties.setProperty("CONTACT_SPREADSHEET_ID", spreadsheetId);
  }

  var sheet = spreadsheet.getSheetByName("Messages");
  if (!sheet) {
    var sheets = spreadsheet.getSheets();
    if (sheets.length === 1 && sheets[0].getLastRow() === 0) {
      sheet = sheets[0];
      sheet.setName("Messages");
    } else {
      sheet = spreadsheet.insertSheet("Messages");
    }
  }

  if (sheet.getLastRow() === 0) {
    sheet.appendRow(["Received at", "Name", "Email", "Subject", "Message", "Delivery status"]);
    sheet.setFrozenRows(1);
    sheet.getRange(1, 1, 1, 6).setFontWeight("bold");
    sheet.autoResizeColumns(1, 6);
  }

  Logger.log("Contact notification recipient is configured.");
  Logger.log("Private response spreadsheet: " + spreadsheet.getUrl());
  Logger.log("Setup complete. Deploy this project as a web app.");

  return { spreadsheetUrl: spreadsheet.getUrl() };
}

function doGet() {
  return HtmlService.createHtmlOutput(
    "<!doctype html><html><body><p>Canadian Cyber Watch contact endpoint is active.</p></body></html>"
  );
}

function doPost(event) {
  var parameters = event && event.parameter ? event.parameter : {};
  // A filled honeypot receives a generic success response and is discarded.
  if (String(parameters.website || "").trim()) {
    return responsePage_(true, false, true);
  }

  var startedAt = Number(parameters.startedAt || 0);
  if (!startedAt || Date.now() - startedAt < 900 || Date.now() - startedAt > 86400000) {
    return responsePage_(false, false);
  }

  try {
    var name = singleLine_(parameters.name, 100);
    var email = singleLine_(parameters.email, 254).toLowerCase();
    var subject = singleLine_(parameters.subject, 140);
    var message = multiLine_(parameters.message, 5000);

    if (!name || !subject || !message || !isValidEmail_(email)) {
      throw new Error("Please provide valid contact details and a message.");
    }

    if (isRateLimited_(email)) {
      throw new Error("Submission limit reached. Please try again later.");
    }

    var properties = PropertiesService.getScriptProperties();
    var recipient = String(properties.getProperty("CONTACT_RECIPIENT_EMAIL") || "").trim();
    var spreadsheetId = properties.getProperty("CONTACT_SPREADSHEET_ID");

    if (!isValidEmail_(recipient) || !spreadsheetId) {
      throw new Error("The contact service has not been initialized. Run setupContactForm() in the Apps Script editor.");
    }

    var spreadsheet = SpreadsheetApp.openById(spreadsheetId);
    var sheet = spreadsheet.getSheetByName("Messages");
    if (!sheet) {
      throw new Error("The response sheet named Messages could not be found.");
    }

    var lock = LockService.getScriptLock();
    lock.waitLock(10000);
    var rowNumber;
    try {
      sheet.appendRow([
        new Date(),
        safeSheetText_(name),
        safeSheetText_(email),
        safeSheetText_(subject),
        safeSheetText_(message),
        "Received — preparing notification"
      ]);
      rowNumber = sheet.getLastRow();
    } finally {
      lock.releaseLock();
    }

    var notificationSent = false;
    try {
      if (MailApp.getRemainingDailyQuota() < 1) {
        throw new Error("Daily email quota is exhausted.");
      }

      MailApp.sendEmail({
        to: recipient,
        subject: "[Canadian Cyber Watch] " + subject,
        body:
          "A new message was submitted through Canadian Cyber Watch.\n\n" +
          "Name: " + name + "\n" +
          "Email: " + email + "\n" +
          "Subject: " + subject + "\n\n" +
          "Message:\n" + message + "\n",
        replyTo: email,
        name: "Canadian Cyber Watch"
      });
      notificationSent = true;
    } catch (mailError) {
      console.error("Contact email notification failed: " + mailError);
    }

    // The message is already stored. A status-cell update must not turn a
    // successful submission into a misleading failure response.
    try {
      sheet.getRange(rowNumber, 6).setValue(
        notificationSent ? "Received — email notification sent" : "Received — email notification failed"
      );
    } catch (statusError) {
      console.error("Could not update contact delivery status: " + statusError);
    }

    return responsePage_(true, notificationSent);
  } catch (error) {
    console.error("Contact form submission failed: " + error);
    return responsePage_(false, false);
  }
}

function isRateLimited_(email) {
  var digest = Utilities.computeDigest(
    Utilities.DigestAlgorithm.SHA_256,
    email,
    Utilities.Charset.UTF_8
  );
  var digestHex = digest.map(function (value) {
    var unsignedValue = (value + 256) % 256;
    return ("0" + unsignedValue.toString(16)).slice(-2);
  }).join("");

  var cache = CacheService.getScriptCache();
  var senderKey = "contact-rate-sender-" + digestHex;
  var globalKey = "contact-rate-global";
  var lock = LockService.getScriptLock();

  // Cache operations are protected by a script lock so simultaneous requests
  // cannot all pass the same limit before the counters are updated.
  lock.waitLock(5000);
  try {
    var senderCount = Number(cache.get(senderKey) || "0");
    var globalCount = Number(cache.get(globalKey) || "0");

    // Best-effort sliding-hour limits: four submissions per sender and
    // thirty submissions across the public form.
    if (senderCount >= 4 || globalCount >= 30) {
      return true;
    }

    cache.put(senderKey, String(senderCount + 1), 3600);
    cache.put(globalKey, String(globalCount + 1), 3600);
    return false;
  } finally {
    lock.releaseLock();
  }
}

function isValidEmail_(value) {
  return /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/.test(String(value || ""));
}

function singleLine_(value, maxLength) {
  return String(value || "")
    .replace(/[\r\n\t]+/g, " ")
    .replace(/[\u0000-\u001F\u007F]/g, "")
    .trim()
    .slice(0, maxLength);
}

function multiLine_(value, maxLength) {
  return String(value || "")
    .replace(/\r\n?/g, "\n")
    .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, "")
    .trim()
    .slice(0, maxLength);
}

function safeSheetText_(value) {
  var text = String(value || "");
  return /^[\s\u00A0]*[=+\-@]/.test(text) ? "'" + text : text;
}

function responsePage_(ok, notified, discarded) {
  var title = ok ? "Message received" : "Message not received";
  var heading = ok ? "Thank you for getting in touch." : "We could not process your message.";
  var description = discarded
    ? "Thank you. You can close this tab."
    : ok
      ? (notified
          ? "Your message has been saved, and an email notification was sent to the site owner."
          : "Your message has been saved. The email notification could not be sent automatically, but the site owner can review the message in the private response sheet.")
      : "Your message was not saved. Return to the About page and try again. If the problem continues, please try again later.";

  var html =
    "<!doctype html><html lang=\"en\"><head>" +
    "<meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">" +
    "<title>" + title + " | Canadian Cyber Watch</title>" +
    "<style>" +
    "body{margin:0;background:#f3f6fa;color:#172334;font:16px/1.6 system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;display:grid;min-height:100vh;place-items:center;padding:24px;box-sizing:border-box}" +
    "main{max-width:620px;width:100%;background:#fff;border:1px solid #e0e7ef;border-radius:16px;padding:32px;box-shadow:0 8px 28px rgba(20,39,61,.06)}" +
    ".mark{display:grid;place-items:center;width:48px;height:48px;border:1px solid #55c3d5;border-radius:10px;color:#087f91;font-weight:800;margin-bottom:24px}" +
    ".eyebrow{color:#087f91;text-transform:uppercase;letter-spacing:.14em;font-size:11px;font-weight:800}" +
    "h1{font-size:clamp(28px,5vw,40px);line-height:1.1;color:#122238;margin:10px 0 16px}" +
    "p{color:#536477}.button{display:inline-block;margin-top:14px;background:#123149;color:#fff;text-decoration:none;border-radius:9px;padding:11px 16px;font-weight:700}" +
    ".note{font-size:13px;border-top:1px solid #e4eaf0;padding-top:16px;margin-top:24px}" +
    "</style></head><body><main>" +
    "<div class=\"mark\">CCW</div>" +
    "<p class=\"eyebrow\">Canadian Cyber Watch</p>" +
    "<h1>" + heading + "</h1>" +
    "<p>" + description + "</p>" +
    "<a class=\"button\" href=\"https://rrazumov-rrs.github.io/canadian-cyber-watch/about/\">Return to About</a>" +
    "<p class=\"note\">You can close this tab after reading the result. Please do not submit the same message again if this page confirms that it was received.</p>" +
    "</main></body></html>";

  // Show the result in the new tab opened by the visitor's form submission.
  // This avoids relying on embedding Apps Script in a third-party iframe.
  return HtmlService.createHtmlOutput(html).setTitle(title);
}
