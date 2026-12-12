# Research review queue

## Purpose

The queue collects keyword-matched items from configured official sources so an editor can investigate them. A queue match is not an incident confirmation and is not published on the public website.

## Files

- `data/research_candidates.json`: candidate records.
- `data/research_seen_source_items.json`: stable IDs and fingerprints used for deduplication.
- `data/research_collector_status.json`: last run, counts, and source failures.
- `data/sources.json`: reviewed source URLs and per-source keyword lists.

## Candidate fields

Each record includes its source title/link, source identity, optional publication timestamp, first-seen and last material update timestamps, category, review status, and review note.

Allowed review statuses:

| Status | Meaning |
|---|---|
| `new` | Newly discovered and not yet assessed |
| `reviewing` | An editor is examining the original source |
| `accepted` | Relevant finding accepted for a next editorial action |
| `rejected` | Not relevant, insufficient evidence, or otherwise unsuitable |
| `duplicate` | Same underlying event already represented elsewhere |

When source details materially change, the collector refreshes source fields but preserves the review status and review note.

## Review procedure

1. Open the linked source, not just the feed headline.
2. Confirm the publication date, affected organization/service, and what the source actually says.
3. Determine whether there is a material Canadian cyber consequence.
4. Check for an existing incident or article before creating anything new.
5. Decide the destination as well as the status: incident register, privacy register, follow-up article, source/reference only, or duplicate. A candidate can be rejected for the incident register but accepted for another editorial destination.
6. Record a short, evidence-based reason. For accepted items, create or update the relevant register record or article using the editorial policy. Do not count follow-up developments as new incidents.
7. To record a decision, edit the candidate JSON fields `review_status` and `review_note` and commit the change. The scheduled collector preserves these fields when it refreshes a source item.

Do not copy confidential evidence, credentials, victim personal information, or sensitive investigative details into this queue.

## Important visibility limitation

The GitHub repository is public. The JSON queue is therefore publicly readable even though its records are not rendered on the website. It is suitable only for public-source metadata and non-sensitive review notes. A genuinely private editorial dashboard would require a separate authenticated backend or private repository.
