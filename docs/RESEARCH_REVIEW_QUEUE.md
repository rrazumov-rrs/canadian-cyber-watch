# Research review queue

## Purpose

The public collector emits keyword-matched source leads for import into the private editorial repository. A match is not an incident confirmation and is not published as a public incident.

## Files

- `data/research_candidates.json`: candidate records.
- `data/research_seen_source_items.json`: stable IDs and fingerprints used for deduplication.
- `data/research_collector_status.json`: last run, counts, and source failures.
- `data/sources.json`: reviewed source URLs and per-source keyword lists.

## Candidate fields

Each record includes its source title/link, source identity, optional publication timestamp, first-seen and last material update timestamps, category, review status, and review note. Where available, page enrichment adds `page_title`, `page_description`, `page_published_at`, `page_modified_at`, `page_author`, `page_publisher`, and `event_start_date` (only when an Event date is explicitly represented in structured source metadata). `enrichment_status` is `complete`, `pending`, or `failed`; failures are retried on later runs. A missing field means the source did not expose a reliable value to the collector.

Allowed review statuses:

| Status | Meaning |
|---|---|
| `new` | Newly discovered and not yet assessed |
| `reviewing` | An editor is examining the original source |
| `accepted` | Relevant finding accepted for a next editorial action |
| `rejected` | Not relevant, insufficient evidence, or otherwise unsuitable |
| `duplicate` | Same underlying event already represented elsewhere |

When source details materially change, the private sync refreshes public source fields while preserving all private editorial fields.

## Review procedure

1. Open the linked source, not just the feed headline.
2. Confirm the publication date, affected organization/service, and what the source actually says.
3. Determine whether there is a material Canadian cyber consequence.
4. Check for an existing incident or article before creating anything new.
5. Decide the destination as well as the status: incident register, privacy register, follow-up article, source/reference only, or duplicate. A candidate can be rejected for the incident register but accepted for another editorial destination.
6. Record a short, evidence-based reason. For accepted items, create or update the relevant register record or article using the editorial policy. Do not count follow-up developments as new incidents.
7. Record decisions only in the private editorial repository. Never edit or store private review fields in the public repository.

Do not copy confidential evidence, credentials, victim personal information, or sensitive investigative details into this queue.

## Visibility and privacy boundary

The public repository and `data/research_candidates.json` are publicly readable. This file is only a machine-readable discovery feed containing public-source metadata. Do not store editorial decisions, internal notes, evidence assessments, review history, personal information, or confidential material here. The private repository `rrazumov-rrs/canadian-cyber-watch-editorial` is the system of record for editorial status, destination, evidence, decision notes, review history, tags, and ownership. The public repository no longer provides an editorial review page.

## Automated page enrichment

The collector attempts to fetch up to 10 linked research pages per run (`research_enrichment_limit` in `data/sources.json`). It extracts standard HTML metadata and JSON-LD fields only. It does not scrape arbitrary page text to guess an affected organization, event date, attack type, victim count, or incident facts. Publication date metadata may fill a missing `published_at`; modified dates remain separate. The original source URL and feed metadata are retained. Failed page requests are marked and retried on a later run; records waiting for the per-run limit are marked `pending`.
