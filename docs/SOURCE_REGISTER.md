# Source register

This registry is a reviewed first-stage monitoring set, not comprehensive Canadian cyber-incident coverage. Automated research-source matches are saved as unreviewed leads in `data/research_candidates.json`; they are not added to the public Advisories or Incident Tracker pages automatically.

## Public technical advisory sources

### Canadian Centre for Cyber Security — Alerts and Advisories

- Official listing: https://www.cyber.gc.ca/en/alerts-advisories
- Atom endpoint: https://www.cyber.gc.ca/api/cccs/atom/v1/get?feed=alerts_advisories&lang=en
- Coverage: Canadian cyber alerts and vendor advisories, including infrastructure-relevant vulnerabilities.
- Use: automatically collected into the public technical Advisories feed after collector validation.
- Attribution and reuse: review the Government of Canada's terms and any source-specific licence before reuse. Commercial reuse is not approved in this registry.
- Terms: https://www.canada.ca/en/transparency/terms.html

### CISA Known Exploited Vulnerabilities (KEV)

- Official catalogue: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- JSON feed: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
- Coverage: global catalogue of vulnerabilities known to be exploited in the wild.
- Canadian relevance: assess product/service prevalence and Canadian impact separately. A CISA KEV addition is vulnerability intelligence, not proof of a Canadian compromise.
- Use: automatically collected into the technical Advisories feed with attribution and a link to CISA.

## Research lead sources — official

The following feeds are keyword-screened and stored separately as candidate leads for human review. A match is not a confirmation of a breach, cyberattack, or Canadian impact.

### Office of the Privacy Commissioner of Canada (OPC)

Official feed directory: https://www.priv.gc.ca/en/rss-feeds/

- Investigations into businesses (PIPEDA): https://www.priv.gc.ca/en/rss/pipeda/
- Investigations into federal institutions (Privacy Act): https://www.priv.gc.ca/en/rss/pa/
- News and announcements: https://www.priv.gc.ca/en/rss/news/
- Coverage: investigation findings, news releases and media advisories relevant to privacy, personal information, and possible cyber incidents.
- Use: keyword-matched items enter the research-review queue. Review the underlying finding or release before classifying an incident.

### Government of Canada — Ontario news feed

- Official feed directory: https://www.canada.ca/en/news/subscribe-emails.html
- Feed: https://api.io.canada.ca/io-server/gc/news/en/v2?atomtitle=Ontario&format=atom&location=on35&orderBy=desc&pick=100&publishedDate%3E=2021-10-25&sort=publishedDate
- Coverage: federal government news associated with Ontario.
- Use: keyword-matched items enter the research-review queue; this is a broad feed and may produce unrelated matches.

### Federal department news feeds

Official feed directory: https://www.canada.ca/en/news/subscribe-emails.html

- Communications Security Establishment: https://api.io.canada.ca/io-server/gc/news/en/v2?atomtitle=Communications+Security+Establishment&dept=communicationssecurity&format=atom&orderBy=desc&pick=50&publishedDate%3E=2021-07-23&sort=publishedDate
- Shared Services Canada: https://api.io.canada.ca/io-server/gc/news/en/v2?atomtitle=Shared+Services+Canada&dept=sharedservices&format=atom&orderBy=desc&pick=50&publishedDate%3E=2021-07-23&sort=publishedDate
- Canada Border Services Agency: https://api.io.canada.ca/io-server/gc/news/en/v2?atomtitle=Canada+Border+Services+Agency&dept=canadaborderservicesagency&format=atom&orderBy=desc&pick=50&publishedDate%3E=2021-07-23&sort=publishedDate
- Canada Revenue Agency: https://api.io.canada.ca/io-server/gc/news/en/v2?atomtitle=Canada+Revenue+Agency&dept=revenueagency&format=atom&orderBy=desc&pick=50&publishedDate%3E=2021-07-23&sort=publishedDate
- Immigration, Refugees and Citizenship Canada: https://api.io.canada.ca/io-server/gc/news/en/v2?atomtitle=Immigration%2C+Refugees+and+Citizenship+Canada&dept=departmentofcitizenshipandimmigration&format=atom&orderBy=desc&pick=50&publishedDate%3E=2021-07-23&sort=publishedDate
- Coverage: official department news that may disclose service interruptions, privacy incidents, cybersecurity matters, or follow-up actions.
- Use: keyword-matched items enter the research-review queue; they are not public advisories or incident records by default.

### Information and Privacy Commissioner of Ontario (IPC)

- What's New: https://www.ipc.on.ca/en/whats-new
- Coverage: investigation reports, breach findings, privacy decisions, and other regulator announcements.
- Collection method: the collector monitors title links on the What's New page because a stable public feed endpoint could not be confirmed. It only creates leads from link titles matching the configured terms; it does not scrape or republish full article content.
- Use: open the linked item and read the original report before accepting a lead. Title-only monitoring can miss relevant items whose titles do not include cyber/privacy keywords.

## Research queue safeguards

- Candidates are stored in `data/research_candidates.json`, separate from `data/advisories.json` and `data/incidents.json`.
- Each candidate starts with `review_status: "new"`. Review statuses are `new`, `reviewing`, `accepted`, `rejected`, and `duplicate`.
- Source updates do not overwrite an editor's review status or review note.
- Keyword matches are discovery prompts only. Do not publish an incident without applying the admission and evidence standards in `EDITORIAL_POLICY.md`.
- The repository is public, so this JSON queue is not a confidential workspace. It contains public-source headlines, links, and review metadata only.

## Scope limitations

This first expansion adds federal regulator and department news plus Ontario privacy-regulator monitoring. It does not yet provide systematic monitoring for every province, municipality, police service, hospital, utility, telecom provider, financial institution, or Canadian news outlet. It must not be described as comprehensive coverage.
