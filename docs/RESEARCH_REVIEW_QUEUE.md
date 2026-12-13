# Public research discovery feed

## Purpose

The public collector emits source-linked research leads for synchronization into the private editorial repository. A keyword match is only a discovery lead, not confirmation of an incident or a decision to publish.

## Public files

- `data/research_candidates.json`: public-source metadata only.
- `data/research_seen_source_items.json`: stable IDs and source fingerprints used for deduplication.
- `data/research_collector_status.json`: last run, counts, and source failures.
- `data/sources.json`: reviewed source URLs and per-source keyword lists.

## Metadata

Candidate records may include the source title and URL, source identity, category, publication timestamp, first-seen and last-updated timestamps, and conservative page metadata such as page title, description, publication/modified dates, author, publisher, and structured event start date.

The collector does not infer affected organizations, incident facts, attack types, victim counts, or attribution from keyword matches. Enrichment is navigation assistance; editors must verify claims against the original source.

## Privacy boundary

This repository is public. The discovery feed must never contain editorial status, destination choices, evidence assessments, decision notes, review history, private tags, owner assignments, personal information, or confidential material. The validator explicitly rejects editorial fields.

All editorial decisions and internal notes belong in the private repository:

https://github.com/rrazumov-rrs/canadian-cyber-watch-editorial

## Collection and retention

The collector checks configured research feeds and approved listing pages, applies source-specific keyword filters, deduplicates by stable source identifiers and URLs, and enriches a bounded number of linked pages per run. Failed page requests are marked and retried later. The feed is retained only as a synchronization source for the private queue; it is not rendered as a public editorial interface.
