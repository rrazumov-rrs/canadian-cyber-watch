# Incident record schema

Each entry in `data/incidents.json` is an object with the following fields:

| Field | Purpose |
|---|---|
| `id` | Stable, unique incident identifier |
| `title` | Concise event title |
| `summary` | Plain-language description of known impact; distinguish confirmed facts from unknowns |
| `organization` | Affected organization or service |
| `province` | Province/territory or `Federal` for nationwide or federal-scope records |
| `category` | Lowercase kebab-case alert-type slug. Common values include `data-breach`, `cyber-incident`, and `service-disruption`; the list is extensible as new, editorially justified incident types are introduced. Routine vulnerability advisories do not belong here |
| `confirmation_status` | `confirmed`, `officially-reported`, or `media-reported`; unverified allegations are not admitted to the public register |
| `first_seen_at` | First public disclosure or first credible report recorded, ISO 8601 |
| `updated_at` | Date of the latest material review or update to the register entry, ISO 8601 |
| `sources` | Array of objects with a descriptive `title` and absolute HTTP(S) `url`; include primary sources wherever available |
| `history` | Chronological array of dated notes documenting disclosure, material updates, and review |

## Dynamic alert types

The Incident Tracker builds its alert-type dropdown from the distinct `category` values present in `data/incidents.json`. When a new category is added to a qualifying incident record, it appears in the dropdown automatically; no page-template change is required. New values must use lowercase kebab-case slugs and still meet the incident-register admission threshold. Unknown category labels receive the neutral tag style until a dedicated colour is assigned in the shared layout.

## Classification guidance

- Use `data-breach` when unauthorized access to or exposure of information is supported by sources.
- Use `service-disruption` for a material cyber-related interruption or precautionary shutdown. Do not label it a data breach unless a source confirms data compromise.
- Use `confirmed` when the affected organization or responsible authority confirms the event. Use `officially-reported` when an authority confirms the information through attributable reporting or an official publication. Use `media-reported` when the available evidence is credible reporting but direct confirmation is not available.
- Keep separate incidents separate when organizations or authorities say they are unrelated. Do not combine incidents merely because they are reported in the same news cycle or mention similar tools.
- State when affected-person counts, technical details, attribution, or remediation status have not been disclosed. Do not infer them.

## Admission threshold

A public register entry must describe a material cyber event affecting a Canadian organization, service, or community, or a material cyber-related interruption to a Canadian-facing service. It must have a directly linked primary source, an attributable organizational or authority statement, or credible reporting with clearly identified sourcing. A routine CVE, patch notice, or global catalogue entry is not an incident record on its own.

Use `service-disruption` for a material outage or precautionary shutdown even when investigators find no data breach. Use `data-breach` only when unauthorized access to or exposure of information is supported by the sources. Use `cyber-incident` for other material events that do not fit those two categories. An unverified allegation is not eligible for this public register.

The build validator enforces the category and confirmation-status choices, ISO 8601 timestamps with time zones, chronological history, unique identifiers, and absolute HTTP(S) source links.
Do not include personal data, credentials, private evidence, leaked material, or unsupported attribution. Every record must pass `scripts/validate_data.py` before publication.
