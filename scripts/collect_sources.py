#!/usr/bin/env python3
"""Collect official Canadian cyber advisories and CISA KEV additions.

This collector publishes source-linked advisory metadata only. It does not
invent incident reports, infer attribution, or rewrite source claims.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILE = ROOT / "data" / "sources.json"
ADVISORIES_FILE = ROOT / "data" / "advisories.json"
SEEN_FILE = ROOT / "data" / "seen_source_items.json"
STATUS_FILE = ROOT / "data" / "collector_status.json"
RESEARCH_FILE = ROOT / "data" / "research_candidates.json"
RESEARCH_SEEN_FILE = ROOT / "data" / "research_seen_source_items.json"
RESEARCH_STATUS_FILE = ROOT / "data" / "research_collector_status.json"
USER_AGENT = "CanadianCyberWatch/0.1 (+https://github.com/rrazumov-rrs/canadian-cyber-watch)"
MAX_BYTES = 8 * 1024 * 1024


class PlainText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self.parts)).strip()


class ResearchPageLinks(HTMLParser):
    """Collect readable anchor text and hrefs from a monitored public page."""
    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self.current_href: str | None = None
        self.current_text: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag.lower() == "a":
            values = dict(attrs)
            self.current_href = values.get("href")
            self.current_text = []

    def handle_data(self, data: str) -> None:
        if self.current_href:
            self.current_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self.current_href:
            self.links.append((self.current_href, " ".join(self.current_text)))
            self.current_href = None
            self.current_text = []


def clean_text(value: str | None, limit: int = 600) -> str:
    if not value:
        return ""
    parser = PlainText()
    parser.feed(html.unescape(value))
    parser.close()
    return parser.text()[:limit]


def parse_datetime(value: str | None) -> str | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def is_http_url(value: object) -> bool:
    """Accept only absolute HTTP(S) links before publishing or requesting them."""
    try:
        parsed = urlsplit(str(value or "").strip())
        return (
            parsed.scheme.lower() in {"http", "https"}
            and bool(parsed.netloc)
            and not parsed.username
            and not parsed.password
        )
    except ValueError:
        return False


def source_category(source: dict, default: str) -> str:
    """Return a configured advisory category, falling back to the source-type default."""
    category = source.get("category", default)
    if not isinstance(category, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", category):
        raise ValueError(f"Invalid advisory category for {source.get('id', 'unknown')}: {category!r}")
    return category


def fetch_bytes(url: str) -> bytes:
    """Fetch a bounded HTTP(S) response with retries for transient failures."""
    if not is_http_url(url):
        raise ValueError(f"Refusing non-HTTP(S) source URL: {url!r}")

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/atom+xml, application/rss+xml, application/xml, application/json, */*",
        },
    )
    retryable_statuses = {408, 425, 429, 500, 502, 503, 504}
    last_error = None

    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=35) as response:
                body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise ValueError(f"Response exceeds {MAX_BYTES} bytes")
            return body
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in retryable_statuses or attempt == 2:
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay = min(max(float(retry_after), 0), 10) if retry_after else 2 ** attempt
            except (TypeError, ValueError):
                delay = 2 ** attempt
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

    raise last_error or RuntimeError("Source request failed without an error detail")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def child_text(element: ET.Element, wanted: set[str]) -> str | None:
    for child in list(element):
        if local_name(child.tag) in wanted:
            value = "".join(child.itertext()).strip()
            if value:
                return value
    return None


def find_link(element: ET.Element) -> str | None:
    for child in list(element):
        if local_name(child.tag) == "link":
            href = child.attrib.get("href")
            rel = child.attrib.get("rel", "alternate")
            if href and rel in ("alternate", ""):
                return href.strip()
            value = (child.text or "").strip()
            if value:
                return value
    return None


def parse_feed(source: dict) -> list[dict]:
    if not is_http_url(source.get("source_page")):
        raise ValueError(f"Invalid source_page for {source.get('id', 'unknown')}")

    root = ET.fromstring(fetch_bytes(source["url"]))
    items: list[dict] = []
    for element in root.iter():
        kind = local_name(element.tag)
        if kind not in {"entry", "item"}:
            continue
        title = clean_text(child_text(element, {"title"}) or "", 240)
        raw_link = find_link(element)
        if not title or not raw_link:
            continue

        # RSS/Atom links may be relative. Resolve them against the feed URL,
        # then reject javascript:, data:, and other non-web schemes.
        link = urljoin(source["url"], raw_link)
        if not is_http_url(link):
            continue

        external_id = child_text(element, {"id", "guid"}) or link
        published = (
            child_text(element, {"published", "updated", "pubdate", "date"})
            or ""
        )
        summary = clean_text(
            child_text(element, {"summary", "description", "content", "encoded"}) or "",
            500,
        )
        items.append({
            "external_id": external_id.strip(),
            "title": title,
            "url": link,
            "published_at": parse_datetime(published),
            "summary": summary,
            "source_id": source["id"],
            "source_name": source["name"],
            "source_url": source["source_page"],
            "category": source_category(source, "cyber-centre-alert"),
            "confirmation_status": "officially-reported",
        })
    return items


def parse_kev(source: dict) -> list[dict]:
    if not is_http_url(source.get("source_page")):
        raise ValueError(f"Invalid source_page for {source.get('id', 'unknown')}")

    payload = json.loads(fetch_bytes(source["url"]).decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("CISA catalog response must be a JSON object")
    rows = payload.get("vulnerabilities", [])
    if not isinstance(rows, list):
        raise ValueError("CISA catalog vulnerabilities field must be a list")
    items: list[dict] = []
    for row in rows:
        cve = str(row.get("cveID", "")).strip()
        if not cve:
            continue
        vendor = str(row.get("vendorProject", "")).strip()
        product = str(row.get("product", "")).strip()
        name = str(row.get("vulnerabilityName", "")).strip()
        subject = " — ".join(part for part in (vendor, product) if part)
        title = f"{cve} added to CISA Known Exploited Vulnerabilities"
        if subject:
            title += f" ({subject})"
        items.append({
            "external_id": cve,
            "title": title[:240],
            "url": source["source_page"],
            "published_at": parse_datetime(str(row.get("dateAdded", ""))),
            "summary": clean_text(str(row.get("shortDescription", "")), 500),
            "source_id": source["id"],
            "source_name": source["name"],
            "source_url": source["source_page"],
            "category": source_category(source, "known-exploited-vulnerability"),
            "confirmation_status": "officially-reported",
            "identifiers": [cve],
            "vendor": vendor,
            "product": product,
            "vulnerability_name": name,
            "required_action": clean_text(str(row.get("requiredAction", "")), 500),
            "due_date": str(row.get("dueDate", "")) or None,
            "known_ransomware_campaign_use": str(row.get("knownRansomwareCampaignUse", "")) or None,
        })
    return items


def stable_id(source_id: str, external_id: str) -> str:
    raw = f"{source_id}:{external_id}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:24]



def record_fingerprint(record: dict) -> str:
    """Hash only fields whose changes should create an updated public record."""
    relevant = {
        key: record.get(key)
        for key in (
            "title", "url", "published_at", "summary", "category",
            "identifiers", "vendor", "product", "vulnerability_name",
            "required_action", "due_date", "known_ransomware_campaign_use",
        )
    }
    payload = json.dumps(relevant, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}") from exc


def write_json(path: Path, payload) -> None:
    """Write complete JSON atomically so interrupted runs cannot truncate data."""
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def keyword_match(text: str, keywords: list[str]) -> bool:
    haystack = text.casefold()
    return any(str(keyword).casefold() in haystack for keyword in keywords if str(keyword).strip())


def parse_research_page(source: dict) -> list[dict]:
    """Monitor a public listing page by title links; matches are review leads only."""
    allowed_host = source.get("allowed_host")
    if not isinstance(allowed_host, str) or not allowed_host.strip():
        raise ValueError(f"Missing allowed_host for research page {source.get('id', 'unknown')}")
    parser = ResearchPageLinks()
    parser.feed(fetch_bytes(source["url"]).decode("utf-8", errors="replace"))
    parser.close()

    items: list[dict] = []
    for raw_link, raw_title in parser.links:
        link = urljoin(source["url"], raw_link)
        if not is_http_url(link):
            continue
        parsed = urlsplit(link)
        if (parsed.hostname or "").lower() != allowed_host.lower():
            continue
        title = clean_text(raw_title, 240)
        if len(title) < 12:
            continue
        if not keyword_match(title, source.get("keywords", [])):
            continue
        items.append({
            "external_id": link,
            "title": title,
            "url": link,
            "published_at": None,
            "summary": "",
            "source_id": source["id"],
            "source_name": source["name"],
            "source_url": source.get("source_page", source["url"]),
            "category": source_category(source, "research-lead"),
        })
    return items



class ResearchPageMetadata(HTMLParser):
    """Extract conservative publication metadata from an official HTML page."""
    def __init__(self) -> None:
        super().__init__()
        self.meta: dict[str, str] = {}
        self.title_parts: list[str] = []
        self.jsonld_parts: list[str] = []
        self._in_title = False
        self._in_jsonld = False
        self._script_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        values = dict(attrs)
        if tag.lower() == "meta":
            key = (values.get("property") or values.get("name") or values.get("itemprop") or "").strip().lower()
            content = (values.get("content") or "").strip()
            if key and content and key not in self.meta:
                self.meta[key] = content
        elif tag.lower() == "title":
            self._in_title = True
        elif tag.lower() == "script" and values.get("type", "").lower() == "application/ld+json":
            self._in_jsonld = True
            self._script_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._in_jsonld:
            self._script_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False
        elif tag.lower() == "script" and self._in_jsonld:
            value = "".join(self._script_parts).strip()
            if value:
                self.jsonld_parts.append(value)
            self._script_parts = []
            self._in_jsonld = False


def structured_nodes(value):
    """Yield JSON-LD objects, including objects nested in @graph or arrays."""
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from structured_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from structured_nodes(child)


def structured_name(value) -> str | None:
    if isinstance(value, str):
        return clean_text(value, 180) or None
    if isinstance(value, dict):
        return clean_text(str(value.get("name") or ""), 180) or None
    if isinstance(value, list):
        for item in value:
            result = structured_name(item)
            if result:
                return result
    return None


def enrich_research_page(record: dict, now: datetime) -> dict:
    """Add source-page metadata; never infer incident facts from keyword matches."""
    enriched = dict(record)
    enriched["enriched_at"] = now.isoformat().replace("+00:00", "Z")
    try:
        parser = ResearchPageMetadata()
        parser.feed(fetch_bytes(record["url"]).decode("utf-8", errors="replace"))
        parser.close()

        meta = parser.meta
        nodes = []
        for raw in parser.jsonld_parts:
            try:
                nodes.extend(structured_nodes(json.loads(raw)))
            except (json.JSONDecodeError, TypeError):
                continue

        def first_meta(*keys: str) -> str:
            for key in keys:
                value = meta.get(key.lower())
                if value:
                    return clean_text(value, 700)
            return ""

        page_title = first_meta("og:title", "twitter:title") or clean_text(" ".join(parser.title_parts), 240)
        page_description = first_meta("og:description", "description", "twitter:description")
        published_raw = first_meta("article:published_time", "datepublished", "date")
        modified_raw = first_meta("article:modified_time", "datemodified", "last-modified")
        author = first_meta("author", "article:author")
        publisher = first_meta("article:publisher", "publisher")

        for node in nodes:
            node_type = node.get("@type", [])
            types = node_type if isinstance(node_type, list) else [node_type]
            types = [str(item).rsplit("/", 1)[-1].casefold() for item in types]
            if not page_title:
                page_title = clean_text(str(node.get("headline") or node.get("name") or ""), 240)
            if not page_description:
                page_description = clean_text(str(node.get("description") or ""), 700)
            if not published_raw:
                published_raw = str(node.get("datePublished") or node.get("dateCreated") or "")
            if not modified_raw:
                modified_raw = str(node.get("dateModified") or "")
            if not author:
                author = structured_name(node.get("author")) or ""
            if not publisher:
                publisher = structured_name(node.get("publisher")) or ""
            if "event" in types and not enriched.get("event_start_date"):
                enriched["event_start_date"] = parse_datetime(str(node.get("startDate") or ""))

        if page_title:
            enriched["page_title"] = page_title
        if page_description:
            enriched["page_description"] = page_description
            if not enriched.get("summary"):
                enriched["summary"] = page_description[:500]
        if author:
            enriched["page_author"] = author
        if publisher:
            enriched["page_publisher"] = publisher

        published_at = parse_datetime(published_raw)
        modified_at = parse_datetime(modified_raw)
        if published_at:
            enriched["page_published_at"] = published_at
            if not enriched.get("published_at"):
                enriched["published_at"] = published_at
        if modified_at:
            enriched["page_modified_at"] = modified_at

        enriched["enrichment_status"] = "complete"
        enriched.pop("enrichment_error", None)
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, UnicodeDecodeError) as exc:
        enriched["enrichment_status"] = "failed"
        enriched["enrichment_error"] = str(exc)[:240]
    return enriched


def research_fingerprint(record: dict) -> str:
    relevant = {
        key: record.get(key)
        for key in ("title", "url", "published_at", "summary", "category")
    }
    payload = json.dumps(relevant, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def collect_research_candidates(config: dict, now: datetime, timezone_name: str) -> None:
    """Collect keyword-matched official-source items into a separate review queue.

    This queue is deliberately separate from the public advisory and incident data.
    A match is a research lead, never an automatically confirmed incident.
    """
    previous = read_json(RESEARCH_SEEN_FILE, {"items": {}})
    seen = previous.get("items", {})
    existing_records = read_json(RESEARCH_FILE, [])
    if not isinstance(existing_records, list):
        raise SystemExit("research_candidates.json must contain a JSON array")
    existing = {}
    for item in existing_records:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        # Public discovery data must never carry editorial decisions or notes.
        public_item = dict(item)
        public_item.pop("review_status", None)
        public_item.pop("review_note", None)
        existing[public_item["id"]] = public_item
    cutoff = now - timedelta(days=int(config.get("research_bootstrap_window_days", 14)))
    sources = [
        *((source, parse_feed) for source in config.get("research_feeds", [])),
        *((source, parse_research_page) for source in config.get("research_pages", [])),
    ]
    successful_sources = 0
    failures: list[dict] = []
    new_count = 0
    updated_count = 0
    enrichment_limit = max(0, int(config.get("research_enrichment_limit", 10)))
    enrichment_attempts = 0

    for source, parser_fn in sources:
        try:
            records = parser_fn(source)
            successful_sources += 1
            for record in records:
                if not keyword_match(
                    f"{record.get('title', '')} {record.get('summary', '')}",
                    source.get("keywords", []),
                ):
                    continue

                candidate_id = stable_id(record["source_id"], record.get("external_id") or record["url"])
                prior = seen.get(candidate_id)
                old = existing.get(candidate_id)
                detected_at = now.isoformat().replace("+00:00", "Z")

                # Use previously verified page dates to suppress historical
                # back-catalogue entries before spending an enrichment request.
                prior_page_date = (
                    record.get("published_at")
                    or (prior.get("page_published_at") if isinstance(prior, dict) else None)
                )
                prior_parsed_date = (
                    datetime.fromisoformat(prior_page_date.replace("Z", "+00:00"))
                    if prior_page_date else None
                )
                if old is None and prior_parsed_date is not None and prior_parsed_date < cutoff:
                    if isinstance(prior, dict):
                        seen[candidate_id] = {
                            **prior,
                            "first_seen_at": prior.get("first_seen_at", detected_at),
                        }
                    continue

                source_fingerprint = research_fingerprint(record)
                prior_source_fingerprint = (
                    prior.get("source_fingerprint", prior.get("fingerprint"))
                    if isinstance(prior, dict) else None
                )
                needs_enrichment = (
                    old is None
                    or old.get("enrichment_status") != "complete"
                    or prior_source_fingerprint != source_fingerprint
                )

                did_enrich = False
                if needs_enrichment and enrichment_attempts < enrichment_limit:
                    record = enrich_research_page(record, now)
                    enrichment_attempts += 1
                    did_enrich = True
                elif needs_enrichment:
                    record["enrichment_status"] = "pending"

                if old and (
                    not did_enrich or record.get("enrichment_status") != "complete"
                ):
                    for field in (
                        "page_title", "page_description", "page_published_at",
                        "page_modified_at", "page_author", "page_publisher",
                        "event_start_date",
                    ):
                        if old.get(field) is not None:
                            record[field] = old[field]
                    if not record.get("summary") and old.get("summary"):
                        record["summary"] = old["summary"]
                    if not record.get("published_at") and old.get("published_at"):
                        record["published_at"] = old["published_at"]

                if (
                    not record.get("published_at")
                    and isinstance(prior, dict)
                    and prior.get("page_published_at")
                ):
                    record["published_at"] = prior["page_published_at"]
                timestamp = record.get("published_at")
                parsed_timestamp = (
                    datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                    if timestamp else None
                )
                fingerprint = research_fingerprint(record)
                # Apply the bootstrap window after page enrichment so a missing
                # feed date can be supplied by the linked official page.
                if old is None and parsed_timestamp is not None and parsed_timestamp < cutoff:
                    seen[candidate_id] = {
                        "fingerprint": fingerprint,
                        "source_fingerprint": source_fingerprint,
                        "page_published_at": record.get("page_published_at"),
                        "first_seen_at": detected_at,
                    }
                    continue

                if old and prior and prior.get("fingerprint") == fingerprint:
                    # Source metadata is retained even when the listing feed is unchanged.
                    if old.get("enrichment_status") == "complete" or record.get("enrichment_status") != "complete":
                        continue
                    candidate = dict(old)
                    candidate.update({
                        key: value for key, value in record.items()
                        if key in {
                            "summary", "published_at", "page_title", "page_description",
                            "page_published_at", "page_modified_at", "page_author",
                            "page_publisher", "event_start_date", "enrichment_status",
                            "enriched_at", "enrichment_error",
                        }
                    })
                    candidate["updated_at"] = detected_at
                    existing[candidate_id] = candidate
                    updated_count += 1
                    continue

                if old:
                    candidate = dict(old)
                    candidate.update({
                        "title": record["title"],
                        "summary": record.get("summary", ""),
                        "url": record["url"],
                        "published_at": timestamp,
                        "source_name": record["source_name"],
                        "source_url": record["source_url"],
                        "category": record["category"],
                        "updated_at": detected_at,
                    })
                    for field in (
                        "page_title", "page_description", "page_published_at",
                        "page_modified_at", "page_author", "page_publisher",
                        "event_start_date", "enrichment_status", "enriched_at",
                        "enrichment_error",
                    ):
                        if field in record:
                            candidate[field] = record[field]
                    updated_count += 1
                else:
                    candidate = {
                        "id": candidate_id,
                        "title": record["title"],
                        "summary": record.get("summary", ""),
                        "url": record["url"],
                        "published_at": timestamp,
                        "source_id": record["source_id"],
                        "source_name": record["source_name"],
                        "source_url": record["source_url"],
                        "category": record["category"],
                        "first_seen_at": detected_at,
                        "updated_at": detected_at,
                        **{
                            field: record[field] for field in (
                                "page_title", "page_description", "page_published_at",
                                "page_modified_at", "page_author", "page_publisher",
                                "event_start_date", "enrichment_status", "enriched_at",
                                "enrichment_error",
                            ) if field in record
                        },
                    }
                    new_count += 1

                # Preserve editor decisions if the source item changes later.
                candidate["source_id"] = record["source_id"]
                existing[candidate_id] = candidate
                seen[candidate_id] = {
                    "fingerprint": fingerprint,
                    "source_fingerprint": source_fingerprint,
                    "page_published_at": candidate.get("page_published_at"),
                    "first_seen_at": candidate.get("first_seen_at", detected_at),
                }

        except (
            urllib.error.URLError, TimeoutError, ValueError, ET.ParseError,
            json.JSONDecodeError, KeyError, UnicodeDecodeError,
        ) as exc:
            failures.append({"source_id": source.get("id", "unknown"), "error": str(exc)[:300]})
            print(f"WARNING: research source {source.get('id', 'source')} failed: {exc}", file=sys.stderr)

    if successful_sources:
        maximum = int(config.get("max_research_candidates", 1000))
        ordered = sorted(
            existing.values(),
            key=lambda item: item.get("published_at") or item.get("first_seen_at", ""),
            reverse=True,
        )[:maximum]
        for item in ordered:
            item.pop("review_status", None)
            item.pop("review_note", None)
        write_json(RESEARCH_FILE, ordered)
        write_json(RESEARCH_SEEN_FILE, {"items": seen})

    write_json(RESEARCH_STATUS_FILE, {
        "checked_at": now.isoformat().replace("+00:00", "Z"),
        "timezone": timezone_name,
        "successful_sources": successful_sources,
        "configured_sources": len(sources),
        "new_candidates": new_count,
        "updated_candidates": updated_count,
        "failed_sources": failures,
    })
    print(
        f"Research sources checked successfully: {successful_sources}/{len(sources)}; "
        f"new leads: {new_count}; updated leads: {updated_count}; "
        f"page enrichments attempted: {enrichment_attempts}/{enrichment_limit}"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Run regardless of Toronto local hour.")
    parser.add_argument("--timezone", default="America/Toronto")
    parser.add_argument("--target-hour", type=int, default=8)
    args = parser.parse_args()

    now = datetime.now(timezone.utc)
    local_now = now.astimezone(ZoneInfo(args.timezone))
    if not args.force and local_now.hour != args.target_hour:
        print(f"Scheduled run skipped: Toronto local time is {local_now:%H:%M}, target hour is {args.target_hour:02d}.")
        return 0

    config = read_json(SOURCE_FILE, {})
    previous = read_json(SEEN_FILE, {"items": {}})
    seen = previous.get("items", {})
    advisories = read_json(ADVISORIES_FILE, [])
    existing = {item.get("id"): item for item in advisories if item.get("id")}
    bootstrap_days = int(config.get("bootstrap_window_days", 21))
    cutoff = now - timedelta(days=bootstrap_days)
    new_items: list[dict] = []
    failures: list[dict] = []
    successful_sources = 0

    sources = [
        *((source, parse_feed) for source in config.get("feeds", [])),
        *((source, parse_kev) for source in config.get("json_catalogs", [])),
    ]

    for source, parser_fn in sources:
        try:
            records = parser_fn(source)
            successful_sources += 1
            for record in records:
                item_id = stable_id(record["source_id"], record["external_id"])
                fingerprint = record_fingerprint(record)
                timestamp = record.get("published_at")
                parsed_timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00")) if timestamp else None
                prior = seen.get(item_id)
                first_seen = now.isoformat().replace("+00:00", "Z")

                if prior is None:
                    # On first deployment, seed historical records without publishing
                    # the entire back catalogue.
                    if parsed_timestamp is not None and parsed_timestamp < cutoff:
                        seen[item_id] = {"fingerprint": fingerprint, "first_seen_at": first_seen}
                        continue
                    record["change_type"] = "new"
                else:
                    prior_fingerprint = prior.get("fingerprint") if isinstance(prior, dict) else None
                    prior_first_seen = prior.get("first_seen_at") if isinstance(prior, dict) else str(prior)
                    if prior_fingerprint == fingerprint:
                        continue
                    # Existing source entries are republished only when relevant
                    # source fields change. Preserve the original first-seen time.
                    record["change_type"] = "material_update" if prior_fingerprint else "new"
                    first_seen = prior_first_seen or first_seen
                    old_record = existing.get(item_id, {})
                    history = list(old_record.get("history", []))
                    history.append({
                        "date": now.isoformat().replace("+00:00", "Z"),
                        "note": "Material source-field change detected; record refreshed from issuing source."
                    })
                    record["history"] = history
                    record["updated_at"] = now.isoformat().replace("+00:00", "Z")

                record["id"] = item_id
                record["first_seen_at"] = first_seen
                record["published_at"] = timestamp or first_seen
                record["date_added"] = timestamp[:10] if timestamp else None
                record["source_type"] = "official"
                seen[item_id] = {"fingerprint": fingerprint, "first_seen_at": first_seen}
                new_items.append(record)
        except (urllib.error.URLError, TimeoutError, ValueError, ET.ParseError, json.JSONDecodeError, KeyError) as exc:
            failures.append({"source_id": source.get("id", "unknown"), "error": str(exc)[:300]})
            print(f"WARNING: {source.get('id', 'source')} failed: {exc}", file=sys.stderr)

    if successful_sources == 0 and sources:
        raise SystemExit("All configured sources failed; leaving public data unchanged.")

    # Retain a bounded, newest-first public advisory list.
    for item in new_items:
        existing[item["id"]] = item
    maximum = int(config.get("max_advisories", 500))
    ordered = sorted(
        existing.values(),
        key=lambda item: item.get("published_at", ""),
        reverse=True,
    )[:maximum]

    write_json(ADVISORIES_FILE, ordered)
    write_json(SEEN_FILE, {"items": seen})
    write_json(STATUS_FILE, {
        "checked_at": now.isoformat().replace("+00:00", "Z"),
        "timezone": args.timezone,
        "new_items": len(new_items),
        "successful_sources": successful_sources,
        "failed_sources": failures,
    })

    collect_research_candidates(config, now, args.timezone)

    print(f"Sources checked successfully: {successful_sources}/{len(sources)}")
    print(f"New advisory records: {len(new_items)}")
    if failures:
        print(f"Source failures: {len(failures)} (see data/collector_status.json)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
