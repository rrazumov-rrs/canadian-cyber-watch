# Technical architecture

## Current foundation

- Astro static site, deployed through GitHub Pages.
- Markdown content collection for long-form reports.
- JSON incident registry for qualifying, editor-reviewed cyber incidents.
- JSON advisory feed for source-linked technical advisories.
- Python validation for public records, research queue records, and source configuration.
- GitHub Actions for scheduled collection and static-site build/deploy.

## Collection streams

### Public technical advisories

The scheduled collector reads the Canadian Centre for Cyber Security Atom feed and CISA's Known Exploited Vulnerabilities JSON catalogue. Validated records are deduplicated and written to `data/advisories.json`. CISA entries are global vulnerability intelligence and do not establish a Canadian incident by themselves.

### Research candidates

The scheduled job checks `research_feeds` and `research_pages` in `data/sources.json`. Feed items and page links are filtered using source-specific keywords and stored in `data/research_candidates.json`, with deduplication state in `data/research_seen_source_items.json` and run results in `data/research_collector_status.json`. This JSON is a public-source discovery feed used by the separate private editorial repository; it is not an editorial workspace.

Research matches are leads, not published incident records. They are kept separate from the public advisory and incident datasets. The private editorial repository imports these public-source leads and holds editorial decisions, private notes, review history, and destination choices. An editor must open the original source, verify the claim and Canadian relevance, and decide whether to update a public register or write an article. The public collector never receives or stores private editorial decisions.

The Ontario IPC What's New page is monitored by title-link matching rather than an RSS feed because a stable feed endpoint was not confirmed. This is a limited discovery method and may miss relevant items whose titles do not contain configured search terms.

### Publication and review

- `data/incidents.json` contains only qualifying, reviewed incident records.
- `data/advisories.json` contains technical advisory records from configured public advisory sources.
- `data/research_candidates.json` is a public-source discovery feed imported by the private editorial repository; it is not an editorial workspace and is not rendered on the public website.
- Original editorial articles remain manually reviewed Markdown content.
- The review queue JSON is in a public GitHub repository. It contains only public-source metadata and must not be used to store confidential notes or personal information.

## Scheduled workflow

GitHub Actions runs the source collector at approximately 8:17 AM America/Toronto. The job updates advisory data, public-source research leads, deduplication manifests, and collector status files. Changes are committed to GitHub. Private editorial decisions remain in the separate private repository. The site deployment workflow validates the datasets, builds Astro, and deploys the static output to GitHub Pages.

## Planned research workflow

1. Collect from a reviewed list of official feeds, advisories, status pages, and reputable Canadian media sources.
2. Normalize source timestamps and record canonical URLs.
3. Deduplicate by source identifiers and canonical links.
4. Review candidates against the existing incident register.
5. Corroborate important claims against primary sources or multiple independent reports.
6. Draft plain-language reporting with technical context where warranted.
7. Validate evidence links, dates, status labels, and editorial rules.
8. Publish only after editorial review; hold ambiguous high-impact claims.
9. Update the incident timeline and integrity manifest.
10. Build and deploy the static site.

## Secrets

External AI-provider credentials, if used, must be stored in GitHub Actions Secrets. Never commit them to the repository or place them in public JSON or Markdown.

## Hosting boundary

GitHub Pages serves static files. It does not provide a persistent server-side database or an always-running research process. Research and publishing jobs run as GitHub Actions workflows and produce versioned static output. A separate backend or paid host may be appropriate if the site later needs live search, user accounts, or a private editorial dashboard.
