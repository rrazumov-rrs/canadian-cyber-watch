# Technical architecture

## Current foundation

- Astro static site, deployed through GitHub Pages.
- Markdown content collection for long-form reports.
- JSON incident registry for structured tracking.
- Python validator for the public incident records.
- SHA-256 manifest generator for content-integrity checks.
- GitHub Actions for build/deploy and a manual research preflight.

## Planned research workflow

1. Collect from a reviewed list of official feeds, advisories, status pages, and reputable Canadian media sources.
2. Normalize source timestamps and record canonical URLs.
3. Deduplicate by organization, event identifiers, affected service, and incident timeline.
4. Compare against the existing incident register; detect only material changes.
5. Corroborate important claims against primary sources or multiple independent reports.
6. Generate a draft with a plain-language summary and technical context.
7. Validate schema, evidence links, dates, status labels, and editorial rules.
8. Publish only items passing all automated gates; hold ambiguous high-impact claims.
9. Update the incident timeline and integrity manifest.
10. Build and deploy the static site.

## Secrets

External AI-provider credentials, if used, must be stored in GitHub Actions Secrets. Never commit them to the repository or place them in public JSON or Markdown.

## Hosting boundary

GitHub Pages serves static files. It does not provide a persistent server-side database or an always-running research process. Research and publishing jobs run as GitHub Actions workflows and produce versioned static output. A separate backend or paid host may be appropriate if the site later needs live search, user accounts, or a database.
