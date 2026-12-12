# Incident record schema

Each entry in `data/incidents.json` is an object with the following fields:

| Field | Purpose |
|---|---|
| `id` | Stable, unique incident identifier |
| `title` | Concise event title |
| `summary` | Plain-language description of known impact |
| `organization` | Affected organization or service |
| `province` | Province/territory or Federal |
| `category` | Incident/vulnerability category |
| `confirmation_status` | confirmed, officially-reported, media-reported, or unverified |
| `first_seen_at` | First timestamp recorded, ISO 8601 |
| `updated_at` | Most recent material update, ISO 8601 |
| `sources` | Array of objects with title and source URL |
| `history` | Chronological array of dated notes |

Do not include personal data, credentials, private evidence, or unsupported attribution. See `scripts/validate_data.py` for the current build-time checks.
