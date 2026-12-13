# Canadian Cyber Watch

Independent coverage of Canadian cybersecurity incidents, vulnerabilities, and digital-service disruptions.

## Project status

The public Astro site and GitHub Pages deployment are active. A scheduled GitHub Actions collector imports source-linked notices from the Canadian Centre for Cyber Security and CISA's Known Exploited Vulnerabilities catalogue into the technical advisory feed. The collector does not create standalone news articles or infer that a global vulnerability is a Canadian incident.

Editorial articles are written and reviewed separately. The incident register is maintained independently and should contain only appropriately sourced records. Candidate discovery is exposed only as public-source metadata for synchronization; all editorial decisions and internal review notes are held in a separate private repository. There is no public editorial review interface.

## Editorial principles

- Maintain two distinct streams: original editorial reporting and the source-linked technical advisory feed.
- Publish standalone articles only when a development is material and the article adds meaningful Canadian context, impact analysis, or an explanation of a response.
- Keep routine vulnerability notices in the advisory feed; link to them from articles when relevant rather than duplicating the notices.
- Publish only new information or material changes; avoid repeating unchanged incidents.
- Prefer primary sources and distinguish official confirmation from media reporting and unverified claims.
- Pair plain-language impact summaries with technical context.
- Record publication and update timestamps, source links, confirmation status, and correction history.
- Treat CISA KEV entries as global vulnerability intelligence, not proof of Canadian exploitation or compromise.
- Withhold high-impact allegations and conflicting claims until adequately corroborated.
- Never publish secrets, personal data, or unsupported attribution.

## Technology

- Astro static site
- GitHub Pages deployment
- GitHub Actions
- Markdown articles and JSON incident records
- Python validation and SHA-256 integrity manifests

## Local development

```bash
npm install
npm run dev
```

## Deployment setup

1. In repository Settings → Pages, select **GitHub Actions** as the build and deployment source.
2. Review the workflow files in `.github/workflows/`.
3. Keep credentials in GitHub Actions secrets; never commit them.
4. Run workflows manually before relying on scheduled collection.

No license has been selected. Until one is added, default copyright rules apply.

## Contact form (Google Apps Script)

The Contact me page uses a Google Apps Script web app to receive visitor submissions. The script emails the configured recipient and records messages in a private Google Sheet. Setup code and detailed instructions are in `google-apps-script/`.

To connect the form:

1. Create a Google Apps Script project and copy in `google-apps-script/Code.gs` and `google-apps-script/appsscript.json`.
2. Run `setupContactForm()` once to authorize the script and create the response spreadsheet.
3. Deploy as a web app that executes as you and is accessible to **Anyone**. Copy the deployed URL ending in `/exec`.
4. Add a GitHub Actions repository variable named `PUBLIC_GOOGLE_APPS_SCRIPT_URL` with that URL.
5. Run the **Build and deploy site** workflow.

The endpoint URL is public; do not put private credentials in it. The script does not expose the spreadsheet to visitors. It uses basic spam controls, but a public form can still attract unwanted submissions. Google Apps Script email quotas apply.
