# Editorial and verification policy

## Publication standard

A report must explain a material event or development affecting a Canadian organization, service, or community. Unchanged status information is not a new article. Updates should be published only when the known facts, impact, response, or remediation materially change.

## Evidence and attribution

1. Prefer official organization statements, government advisories, regulators, service-status pages, and vendor security notices.
2. Maintain a source URL for every material factual claim.
3. Label information according to its evidence: confirmed, officially reported, media reported, or unverified.
4. A media report is not an official confirmation. Do not upgrade its status without corroboration.
5. Conflicting or high-impact allegations remain unpublished until sufficiently corroborated.

## Two publication streams

Canadian Cyber Watch maintains two distinct public streams:

1. **Editorial reporting:** Original articles about material cybersecurity incidents, confirmed service disruptions, meaningful government or organizational responses, and developments with clear Canadian relevance. A standalone article must add context or analysis beyond repeating an advisory headline. The article should explain impact, what is confirmed, what remains unknown, and why the development matters.
2. **Technical advisory feed:** A source-linked record of official vulnerability notices, vendor security announcements, and exploited-vulnerability catalogue updates. Routine notices belong in this feed by default and do not automatically become standalone articles.

Promote an advisory into editorial reporting only when there is a material reason to do so, such as confirmed exploitation with meaningful Canadian exposure, a significant response or remediation deadline affecting Canadian organizations, a material change to affected versions or risk, or a broader event requiring explanation. Avoid duplicating the same facts across multiple articles; link to the advisory entry instead.

CISA KEV catalogue entries describe global vulnerability intelligence. They are not evidence of a Canadian incident or Canadian exploitation unless a separate source establishes that connection. Label source origin and scope clearly.

## Audience format

Every article should provide:
- A plain-language summary and who may be affected.
- What is known, what is not known, and when the information was verified.
- Technical detail appropriate to a defender or IT professional.
- Recommended defensive actions only when supported by an authoritative source.
- Publication time, latest update time, sources, status, and update history.

## Incident register admission standard

Add a record only when all of the following are true:

- The event has a material cyber-security consequence for a Canadian organization, service, or community, or materially disrupted a Canadian-facing service.
- The event is supported by a named primary source, an attributable statement from the affected organization or responsible authority, or credible reporting that clearly identifies its evidence and is independently corroborated where practical.
- The record can explain what is known, what is not known, the affected organization or service, and the current response or restoration status where disclosed.
- The record can link directly to the source material.

Keep confirmed data breaches, other cyber incidents, and cyber-related service disruptions distinct. A precautionary shutdown may qualify as a service-disruption record when it materially affects service, but must not be labelled a data breach unless data compromise is supported. An unverified allegation does not qualify for the public register.

Routine CVEs, vendor patches, general threat warnings, and catalogue additions remain in the technical advisory feed. Promote an advisory into the incident register only when credible evidence establishes a material real-world event or service impact with Canadian relevance. The existence of a vulnerability, its inclusion in CISA KEV, or generic exploitation elsewhere does not by itself establish a Canadian incident.

Use the least assertive confirmation label supported by the evidence. When only credible media reporting is available, use `media-reported`; do not imply direct organizational confirmation. Keep distinct events separate unless authoritative evidence establishes that they are connected.

Review open records when a material new statement appears, update the `updated_at` value and append a dated history note, and retain the original publication/disclosure date as `first_seen_at`. Do not create a new article for a routine status check. Update an existing article or register entry only when impact, response, affected scope, or remediation materially changes.

## Corrections

Correct material errors promptly and preserve an update-history entry describing what changed. Do not silently rewrite a material factual error.

## Privacy and safety

Do not publish credentials, personal information, private incident evidence, or unredacted victim data. Do not reproduce exploit instructions or details that would facilitate abuse. Avoid unsupported attribution to individuals or threat actors.

## Automation rule

The scheduled collector may automatically add source-linked records to the **technical advisory feed** after the configured validation checks pass. This is not automatic editorial reporting: it must not create standalone articles, infer Canadian impact, or describe a global catalogue entry as a Canadian incident.

Standalone editorial articles remain subject to human review of the source material, Canadian relevance, evidence, wording, privacy, and defensive recommendations. Automation may assist with drafting, classification, and comparisons, but must not bypass those review gates.

## Source licensing and attribution

The Government of Canada's general terms permit reproduction of its website material for non-commercial purposes, subject to accuracy, attribution, and linking conditions. Commercial redistribution generally requires prior written permission unless a specific licence says otherwise. Review the terms applying to each source and any third-party material before reuse. See the [Government of Canada terms and conditions](https://www.canada.ca/en/transparency/terms.html).

The Canadian Cyber Centre feed is currently classified as non-commercial reuse only in this project's source registry. Do not use its reproduced titles, summaries, or other feed content in an advertising-, subscription-, sponsorship-, or otherwise commercial publication until the relevant written permission or licence is confirmed. Continue to link readers to the official source.

Credit the Canadian Centre for Cyber Security and link to the original advisory. CISA KEV records must likewise link to CISA's official catalogue, and global vulnerability information must not be misrepresented as a Canadian incident.
