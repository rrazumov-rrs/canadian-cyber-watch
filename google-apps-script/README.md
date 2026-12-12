# Google Apps Script contact form

This project powers the Contact me form on Canadian Cyber Watch. It sends submitted messages to the configured notification address and stores each message in a Google Sheet owned by the account that deploys the script.

## 1. Create the Apps Script project

1. Sign in to the Google account that should receive contact messages.
2. Open [Google Apps Script](https://script.google.com/) and create a **New project**.
3. Open the repository file \`google-apps-script/Code.gs\`, copy its full contents, and replace the starter code in the Apps Script editor.
4. In Apps Script, open **Project Settings**, enable **Show "appsscript.json" manifest file in editor**, then open \`appsscript.json\` and replace its contents with the repository's \`google-apps-script/appsscript.json\`.
5. Save the project.

## 2. Initialize storage and authorize Google services

1. Select \`setupContactForm\` in the function selector and click **Run**.
2. Review Google's authorization prompt and allow the script to create a spreadsheet and send email notifications.
3. Check the execution log. The setup function reports the notification recipient and the private spreadsheet URL it created.
4. The spreadsheet is created in the deploying account's Google Drive. Do not share it publicly.

By default, the script uses the Google account running \`setupContactForm()\` as the notification recipient. To use a different address, open **Project Settings → Script Properties** and set \`CONTACT_RECIPIENT_EMAIL\` to the desired address. The \`CONTACT_SPREADSHEET_ID\` property is created automatically; do not remove it.

## 3. Deploy as a public web app

1. Click **Deploy → New deployment**.
2. Select **Web app** as the deployment type.
3. Set **Execute as** to **Me** (the deploying account).
4. Set **Who has access** to **Anyone**, so visitors can submit without signing in to Google. Your Google Workspace administrator may restrict anonymous deployments.
5. Click **Deploy**, complete any authorization prompts, and copy the web app URL ending in \`/exec\`.

The endpoint is public by design. The script only exposes a message-submission handler; it does not provide visitors access to the spreadsheet or your Gmail inbox. Keep the script owner account secure.

## 4. Connect GitHub Pages

In the GitHub repository, open **Settings → Secrets and variables → Actions → Variables → New repository variable**.

- **Name:** \`PUBLIC_GOOGLE_APPS_SCRIPT_URL\`
- **Value:** the deployed Apps Script web app URL ending in \`/exec\`

This URL is a public endpoint, not a secret. Save the variable, then run the **Build and deploy site** workflow from the repository's **Actions** tab (or push a commit to \`main\`). The Contact me form is disabled until this variable is available to the build.

## 5. Test the form

1. Open the deployed Contact me page.
2. Submit a test message using an email address you can access.
3. Confirm the message appears in the private Google Sheet and the email notification arrives.
4. Use **Reply** on the notification to respond to the sender; the sender's address is set as Reply-To.

## Maintenance and security notes

- If you edit the Apps Script code after deploying it, open **Deploy → Manage deployments**, edit the web app deployment, select **New version**, and deploy again.
- The script includes a hidden honeypot field, basic submission timing checks, input validation, spreadsheet formula-injection protection, and a per-sender rate limit. These are basic anti-abuse controls, not a guarantee against spam. Add a CAPTCHA or stronger abuse controls if the public endpoint is targeted.
- Messages are stored in your Google Sheet and emailed to the configured recipient. Define your own retention period and periodically delete messages you no longer need.
- Do not ask visitors to send passwords, authentication codes, financial details, or sensitive personal information.
- Consumer Google accounts currently have a lower daily email-recipient quota than many Google Workspace accounts. Google can change quotas; see the [Apps Script quotas page](https://developers.google.com/apps-script/guides/services/quotas).
- Apps Script must be deployed as a web app. A test URL ending in \`/dev\` is only for users with edit access; use the deployed \`/exec\` URL on the public website.
