# Initial source register

This is a small first-stage set of sources. It is not a complete coverage model for Canadian cyber incidents.

## Canadian Centre for Cyber Security — Alerts and Advisories

- Official listing: https://www.cyber.gc.ca/en/alerts-advisories
- Atom endpoint: https://www.cyber.gc.ca/api/cccs/atom/v1/get?feed=alerts_advisories&lang=en
- Coverage: Canadian cyber alerts and vendor advisories, including infrastructure-relevant vulnerabilities.
- Attribution: Canadian Centre for Cyber Security.
- Reuse: treat the feed content as non-commercial reproduction only under the Government of Canada's general terms unless a source-specific licence or written permission says otherwise. Commercial redistribution requires prior written permission in the general case.
- Terms: https://www.canada.ca/en/transparency/terms.html

## CISA Known Exploited Vulnerabilities (KEV)

- Official catalogue: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- JSON feed: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
- Coverage: global catalogue of vulnerabilities known to be exploited in the wild.
- Canadian relevance: assess product/service prevalence and Canadian impact separately. A CISA KEV addition is vulnerability intelligence, not proof of a Canadian compromise.
- Attribution: CISA and link to the official catalogue.

## Important limitation

The first automated collector provides source-linked advisory and exploited-vulnerability records only. It does not yet discover, corroborate, or automatically write full incident/news articles about Canadian organizations. Broader sources for federal/provincial services, municipalities, healthcare, utilities, telecom, banking, and Canadian news need to be added and reviewed before calling the publication's incident coverage comprehensive.
