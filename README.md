# Canadian Cyber Watch

Independent coverage of Canadian cybersecurity incidents, vulnerabilities, and digital-service disruptions.

## Project status

This repository contains the initial publication platform and automation scaffolding. Automated collection and publishing are not active until source configuration, provider credentials, and editorial validation are reviewed.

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

```bash
npm install
npm run dev
```

## Deployment setup

1. In repository Settings → Pages, select **GitHub Actions** as the build and deployment source.
2. Review the workflow files in `.github/workflows/`.
3. Add API credentials only as GitHub Actions secrets after the reporting pipeline is implemented.
4. Run workflows manually before enabling scheduled publication.

No license has been selected. Until one is added, default copyright rules apply.

## About page contact form

The Contact me page reads the GitHub Actions repository variable `PUBLIC_CONTACT_EMAIL` at build time. Set it under Settings → Secrets and variables → Actions → Variables. This address is public in the generated static site because the form uses a `mailto:` link.

The contact form on the Contact me page opens the visitor's configured email application with the message prefilled. It does not send or store messages on the website server. A hosted form service would be needed for direct server-side delivery.
