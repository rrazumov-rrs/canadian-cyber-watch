#!/usr/bin/env python3
"""Validate public records and collector configuration before the site is built."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INCIDENTS = DATA / "incidents.json"
ADVISORIES = DATA / "advisories.json"
SOURCES = DATA / "sources.json"

REQUIRED_INCIDENT_FIELDS = {
    "id", "title", "summary", "organization", "province",
    "category", "confirmation_status", "first_seen_at",
    "updated_at", "sources", "history",
}
REQUIRED_ADVISORY_FIELDS = {
    "id", "title", "url", "published_at", "source_id",
    "source_name", "source_url", "category", "confirmation_status",
}
ALLOWED_STATUS = {"confirmed", "officially-reported", "media-reported", "unverified"}
# Incident alert types are extensible. New categories must use a lowercase kebab-case
# slug; routine vulnerability notices still belong in the separate advisory feed.
INCIDENT_CATEGORY_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_INCIDENT_STATUS = {"confirmed", "officially-reported", "media-reported"}


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Could not read {path.relative_to(ROOT)}: {exc}") from exc


def non_empty_string(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_http_url(value) -> bool:
    """Only allow absolute web URLs; unsafe schemes must never reach an href."""
    if not non_empty_string(value):
        return False
    try:
        parsed = urlsplit(value.strip())
        return (
            parsed.scheme.lower() in {"http", "https"}
            and bool(parsed.netloc)
            and not parsed.username
            and not parsed.password
        )
    except ValueError:
        return False


def parse_iso_datetime(value, label: str) -> datetime:
    if not non_empty_string(value):
        raise SystemExit(f"{label} must be a non-empty ISO 8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SystemExit(f"{label} is not a valid ISO 8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise SystemExit(f"{label} must include a timezone")
    return parsed


def validate_incidents() -> int:
    records = read_json(INCIDENTS)
    if not isinstance(records, list):
        raise SystemExit("incidents.json must contain a JSON array")

    seen = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise SystemExit(f"Incident at index {index} must be an object")
        missing = REQUIRED_INCIDENT_FIELDS - set(record)
        if missing:
            raise SystemExit(f"Incident {index}: missing fields: {sorted(missing)}")

        incident_id = record["id"]
        if not non_empty_string(incident_id):
            raise SystemExit(f"Incident {index}: id must be a non-empty string")
        if incident_id in seen:
            raise SystemExit(f"Duplicate incident id: {incident_id}")
        seen.add(incident_id)

        for field in ("title", "summary", "organization", "province"):
            if not non_empty_string(record.get(field)):
                raise SystemExit(f"{incident_id}: {field} must be a non-empty string")

        category = record["category"]
        if not non_empty_string(category) or not INCIDENT_CATEGORY_SLUG.fullmatch(category):
            raise SystemExit(
                f"{incident_id}: category must be a lowercase kebab-case slug "
                "(for example, data-breach or service-disruption); "
                "routine vulnerability notices belong in advisories"
            )

        status = record["confirmation_status"]
        if status not in ALLOWED_INCIDENT_STATUS:
            raise SystemExit(
                f"{incident_id}: incident register does not accept {status!r}; "
                "use confirmed, officially-reported, or media-reported records only"
            )

        first_seen = parse_iso_datetime(record["first_seen_at"], f"{incident_id}.first_seen_at")
        updated = parse_iso_datetime(record["updated_at"], f"{incident_id}.updated_at")
        if updated < first_seen:
            raise SystemExit(f"{incident_id}: updated_at cannot be earlier than first_seen_at")

        sources = record["sources"]
        if not isinstance(sources, list) or not sources:
            raise SystemExit(f"{incident_id}: at least one source is required")
        for source_index, source in enumerate(sources):
            if not isinstance(source, dict) or not non_empty_string(source.get("title")):
                raise SystemExit(f"{incident_id}: source {source_index} needs a title")
            if not is_http_url(source.get("url")):
                raise SystemExit(f"{incident_id}: source {source_index} URL must be absolute HTTP(S)")

        history = record["history"]
        if not isinstance(history, list) or not history:
            raise SystemExit(f"{incident_id}: history must include an initial entry")
        prior_history_date = None
        for history_index, entry in enumerate(history):
            if not isinstance(entry, dict) or not non_empty_string(entry.get("note")):
                raise SystemExit(f"{incident_id}: history entry {history_index} needs a note")
            entry_date = parse_iso_datetime(
                f"{entry.get('date')}T00:00:00Z" if non_empty_string(entry.get("date")) else None,
                f"{incident_id}.history[{history_index}].date",
            )
            if prior_history_date and entry_date < prior_history_date:
                raise SystemExit(f"{incident_id}: history entries must be chronological")
            if entry_date > updated:
                raise SystemExit(f"{incident_id}: history date cannot be later than updated_at")
            prior_history_date = entry_date

    return len(records)


def validate_advisories() -> int:
    records = read_json(ADVISORIES)
    if not isinstance(records, list):
        raise SystemExit("advisories.json must contain a JSON array")

    seen = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise SystemExit(f"Advisory at index {index} must be an object")
        missing = REQUIRED_ADVISORY_FIELDS - set(record)
        if missing:
            raise SystemExit(f"Advisory {index}: missing fields: {sorted(missing)}")

        advisory_id = record["id"]
        if not non_empty_string(advisory_id):
            raise SystemExit(f"Advisory {index}: id must be a non-empty string")
        if advisory_id in seen:
            raise SystemExit(f"Duplicate advisory id: {advisory_id}")
        seen.add(advisory_id)

        category = record["category"]
        if not non_empty_string(category) or not INCIDENT_CATEGORY_SLUG.fullmatch(category):
            raise SystemExit(
                f"{advisory_id}: category must be a lowercase kebab-case slug"
            )

        if record["confirmation_status"] not in ALLOWED_STATUS:
            raise SystemExit(f"{advisory_id}: invalid confirmation_status")
        for field in ("url", "source_url"):
            if not is_http_url(record[field]):
                raise SystemExit(f"{advisory_id}: {field} must be an absolute HTTP(S) URL")

        parse_iso_datetime(record["published_at"], f"{advisory_id}.published_at")

    return len(records)


def validate_sources() -> int:
    config = read_json(SOURCES)
    if not isinstance(config, dict):
        raise SystemExit("sources.json must contain a JSON object")

    seen = set()
    count = 0
    for group in ("feeds", "json_catalogs"):
        entries = config.get(group, [])
        if not isinstance(entries, list):
            raise SystemExit(f"sources.json: {group} must be a list")
        for index, source in enumerate(entries):
            if not isinstance(source, dict):
                raise SystemExit(f"sources.json: {group}[{index}] must be an object")
            source_id = source.get("id")
            if not non_empty_string(source_id) or not non_empty_string(source.get("name")):
                raise SystemExit(f"sources.json: {group}[{index}] needs an id and name")
            if source_id in seen:
                raise SystemExit(f"sources.json: duplicate source id {source_id}")
            seen.add(source_id)
            category = source.get("category")
            if category is not None and (
                not non_empty_string(category) or not INCIDENT_CATEGORY_SLUG.fullmatch(category)
            ):
                raise SystemExit(
                    f"sources.json: {source_id} category must be a lowercase kebab-case slug"
                )
            for field in ("url", "source_page"):
                if not is_http_url(source.get(field)):
                    raise SystemExit(
                        f"sources.json: {source_id} {field} must be an absolute HTTP(S) URL"
                    )
            count += 1

    if count == 0:
        raise SystemExit("sources.json must configure at least one source")
    return count


def main() -> None:
    incident_count = validate_incidents()
    advisory_count = validate_advisories()
    source_count = validate_sources()
    print(
        "Validated "
        f"{incident_count} qualifying incident(s), "
        f"{advisory_count} advisory record(s), and "
        f"{source_count} collector source(s)."
    )


if __name__ == "__main__":
    main()
