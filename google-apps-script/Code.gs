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
  var token = String(parameters.token || "");

  // A filled honeypot receives a generic success response and is discarded.
  if (String(parameters.website || "").trim()) {
    return responsePage_(token, true, false);
  }

  var startedAt = Number(parameters.startedAt || 0);
  if (!startedAt || Date.now() - startedAt < 900 || Date.now() - startedAt > 86400000) {
    return responsePage_(token, false, false);
  }

  try {
    if (!/^[a-f0-9]{32}$/.test(token)) {
      throw new Error("Invalid submission token.");
    }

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

    sheet.getRange(rowNumber, 6).setValue(
      notificationSent ? "Received — email notification sent" : "Received — email notification failed"
    );

    return responsePage_(token, true, notificationSent);
  } catch (error) {
    console.error("Contact form submission failed: " + error);
    return responsePage_(token, false, false);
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
  var key = "contact-rate-" + digestHex;
  var lock = LockService.getScriptLock();

  lock.waitLock(5000);
  try {
    var count = Number(cache.get(key) || "0");
    if (count >= 4) {
      return true;
    }
    cache.put(key, String(count + 1), 3600);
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

function responsePage_(token, ok, notified) {
  var safeToken = /^[a-f0-9]{32}$/.test(token) ? token : "";
  var payload = JSON.stringify({
    type: "ccw-contact-form-response",
    token: safeToken,
    ok: Boolean(ok),
    notified: Boolean(notified)
  }).replace(/</g, "\\u003c");

  var html =
    "<!doctype html><html><head><meta charset=\"utf-8\"><title>Contact form response</title></head>" +
    "<body><p>Submission response received.</p>" +
    "<script>(function(){var message=" + payload + ";try{window.top.postMessage(message, \"https://rrazumov-rrs.github.io\");}catch(error){window.parent.postMessage(message, \"https://rrazumov-rrs.github.io\");}})();</script>" +
    "</body></html>";

  return HtmlService.createHtmlOutput(html)
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}
