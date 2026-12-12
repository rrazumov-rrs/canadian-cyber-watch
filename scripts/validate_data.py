#!/usr/bin/env python3
"""Validate public incident records before the static site is built."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCIDENTS = ROOT / "data" / "incidents.json"
REQUIRED = {
    "id", "title", "summary", "organization", "province",
    "category", "confirmation_status", "first_seen_at",
    "updated_at", "sources", "history"
}
ALLOWED_STATUS = {"confirmed", "officially-reported", "media-reported", "unverified"}


def main() -> None:
    try:
        records = json.loads(INCIDENTS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Could not read incidents.json: {exc}") from exc

    if not isinstance(records, list):
        raise SystemExit("incidents.json must contain a JSON array")

    seen = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise SystemExit(f"Incident at index {index} must be an object")
        missing = REQUIRED - set(record)
        if missing:
            raise SystemExit(f"Incident {index}: missing fields: {sorted(missing)}")
        incident_id = record["id"]
        if not isinstance(incident_id, str) or not incident_id.strip():
            raise SystemExit(f"Incident {index}: id must be a non-empty string")
        if incident_id in seen:
            raise SystemExit(f"Duplicate incident id: {incident_id}")
        seen.add(incident_id)

        if record["confirmation_status"] not in ALLOWED_STATUS:
            raise SystemExit(f"{incident_id}: invalid confirmation_status")
        if not isinstance(record["sources"], list) or not record["sources"]:
            raise SystemExit(f"{incident_id}: at least one source is required")
        for source in record["sources"]:
            if not isinstance(source, dict) or not source.get("url") or not source.get("title"):
                raise SystemExit(f"{incident_id}: every source needs title and url")
            if not source["url"].startswith(("https://", "http://")):
                raise SystemExit(f"{incident_id}: source URLs must use HTTP or HTTPS")
        if not isinstance(record["history"], list) or not record["history"]:
            raise SystemExit(f"{incident_id}: history must include an initial entry")

    print(f"Validated {len(records)} incident record(s).")


if __name__ == "__main__":
    main()
