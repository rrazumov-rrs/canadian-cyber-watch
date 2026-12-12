# Google Apps Script contact form

This project powers the About form on Canadian Cyber Watch. It sends submitted messages to the inbox you configure and stores each submission in a private Google Sheet owned by the account that deploys the script.

## 1. Create the Apps Script project

1. Sign in to the Google account that should receive contact messages.
2. Open [Google Apps Script](https://script.google.com/) and create a **New project**.
3. Open the repository file `google-apps-script/Code.gs`, copy its full contents, and replace the starter code in the Apps Script editor.
4. In Apps Script, open **Project Settings**, enable **Show "appsscript.json" manifest file in editor**, then open `appsscript.json` and replace its contents with the repository's `google-apps-script/appsscript.json`.
5. Save the project.

## 2. Set the private notification address and initialize storage

1. In Apps Script, open **Project Settings → Script Properties → Add script property**.
2. Add this property:
   - **Property:** `CONTACT_RECIPIENT_EMAIL`
   - **Value:** the email inbox where you want to receive website messages.
3. Save the property. It is stored in Apps Script, not in the public GitHub repository or website.
4. Return to the editor, select `setupContactForm` in the function selector, and click **Run**.
5. Review Google's authorization prompt and allow the script to create a spreadsheet and send email notifications.
6. Check the execution log. The setup function reports the private response spreadsheet URL it created. Open it from your Google account and keep it private.

The script does not read your Gmail inbox. It only uses Google's mail-sending service to notify you about incoming form submissions. The sender's email is placed in the notification's Reply-To field so you can reply directly. The website submits the form into a new browser tab, where Apps Script displays a visible success or failure result. It does not embed the Apps Script web app in a hidden iframe.

## 3. Deploy as a public web app

1. Click **Deploy → New deployment**.
2. Select **Web app** as the deployment type.
3. Set **Execute as** to **Me** (the deploying account).
4. Set **Who has access** to **Anyone**, so visitors can submit without signing in to Google. Your Google Workspace administrator may restrict anonymous deployments.
5. Click **Deploy**, complete any authorization prompts, and copy the web app URL ending in `/exec`. Do not use a test URL ending in `/dev`.

The public endpoint can accept submissions, but it does not expose the spreadsheet, its contents, or the configured notification address.

## 4. Connect GitHub Pages

In the GitHub repository, open **Settings → Secrets and variables → Actions → Variables → New repository variable**.

- **Name:** `PUBLIC_GOOGLE_APPS_SCRIPT_URL`
- **Value:** the deployed Apps Script web app URL ending in `/exec`

This URL is a public endpoint, not a secret. The current deployment workflow includes the configured endpoint as a fallback, so the repository variable is optional. Setting `PUBLIC_GOOGLE_APPS_SCRIPT_URL` is still recommended because it lets you change the endpoint without editing the workflow. After saving the variable, run the **Build and deploy site** workflow from the repository's **Actions** tab (or push a commit to `main`).

## 5. Test the live form

1. Open the deployed [About page](https://rrazumov-rrs.github.io/canadian-cyber-watch/about/).
2. Submit a test message using an email address you can access. The response opens in a new browser tab.
3. Confirm the response page says the message was received, then check the private Google Sheet and notification inbox.
4. Reply to the notification to respond to the sender; the sender's address is set as Reply-To.

Check **Apps Script → Executions** if a test fails. A successful submission is saved to the sheet even when the email notification fails; the sheet's Delivery status column records the outcome.

## Maintenance and security notes

- If you update `Code.gs` in the GitHub repository, copy the complete updated file into your Apps Script editor, save it, then open **Deploy → Manage deployments**, edit the existing web app deployment, select **New version**, and deploy again. Keep the same deployment URL if you edit the existing deployment.
- The script includes a hidden honeypot field, submission-timing checks, input validation, spreadsheet formula-injection protection, a best-effort per-sender limit (four submissions per hour), and a best-effort site-wide limit (thirty submissions per hour). Apps Script cache limits are abuse controls, not guaranteed security boundaries or a substitute for CAPTCHA and monitoring.
- The About page temporarily retains a randomly generated, token-shaped form field for compatibility with an older deployed script version. The older server checked only its format, so this field is **not** authentication or CSRF protection. The current `Code.gs` no longer requires or relies on it.
- Messages are stored in your Google Sheet and emailed to the configured recipient. Set a retention period and periodically delete messages you no longer need.
- Do not ask visitors to send passwords, authentication codes, financial details, or sensitive personal information.
- Apps Script email quotas vary by account type and may change. See Google's [Apps Script quotas page](https://developers.google.com/apps-script/guides/services/quotas).
- If the Apps Script deployment is blocked by a Google Workspace administrator or public access is unavailable for your account, the form cannot accept anonymous visitor submissions until that restriction is resolved.

