# Canadian Cyber Watch

Independent coverage of Canadian cybersecurity incidents, vulnerabilities, and digital-service disruptions.

## Project status

This repository contains the publication platform and automation scaffolding. Automated collection and publishing are not active until source configuration, provider credentials, and editorial validation are reviewed.

## Editorial principles

- Publish only new information or material changes; avoid repeating unchanged incidents.
- Prefer primary sources and distinguish official confirmation from media reporting and unverified claims.
- Pair plain-language impact summaries with technical context.
- Record publication and update timestamps, source links, confirmation status, and correction history.
- Withhold high-impact allegations and conflicting claims until adequately corroborated.
- Never publish secrets, personal data, or unsupported attribution.

## Planned technology

- Astro static site
- GitHub Pages deployment
- GitHub Actions
- Markdown articles and JSON incident records
- Python validation and SHA-256 integrity manifests

## Local development

\`\`\`bash
npm install
npm run dev
\`\`\`

## Deployment setup

1. In repository Settings → Pages, select **GitHub Actions** as the build and deployment source.
2. Review the workflow files in \`.github/workflows/\`.
3. Add API credentials only as GitHub Actions secrets after the reporting pipeline is implemented.
4. Run workflows manually before enabling scheduled publication.

No license has been selected. Until one is added, default copyright rules apply.

## Contact form (Google Apps Script)

The Contact me page uses a Google Apps Script web app to receive visitor submissions. The script emails the configured recipient and records messages in a private Google Sheet. Setup code and detailed instructions are in \`google-apps-script/\`.

To connect the form:

1. Create a Google Apps Script project and copy in \`google-apps-script/Code.gs\` and \`google-apps-script/appsscript.json\`.
2. Run \`setupContactForm()\` once to authorize the script and create the response spreadsheet.
3. Deploy as a web app that executes as you and is accessible to **Anyone**. Copy the deployed URL ending in \`/exec\`.
4. Add a GitHub Actions repository variable named \`PUBLIC_GOOGLE_APPS_SCRIPT_URL\` with that URL.
5. Run the **Build and deploy site** workflow.

The endpoint URL is public; do not put private credentials in it. The script does not expose the spreadsheet to visitors. It uses basic spam controls, but a public form can still attract unwanted submissions. Google Apps Script email quotas apply.
