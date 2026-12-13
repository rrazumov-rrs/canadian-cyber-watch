from __future__ import annotations

import io
import sys
import tempfile
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect_sources as collector


class CollectorTests(unittest.TestCase):
    def test_http_url_validation_rejects_unsafe_schemes_and_credentials(self):
        self.assertTrue(collector.is_http_url("https://www.canada.ca/advisories"))
        self.assertFalse(collector.is_http_url("javascript:alert(1)"))
        self.assertFalse(collector.is_http_url("file:///etc/passwd"))
        self.assertFalse(collector.is_http_url("https://user:pass@example.com/"))

    def test_datetime_is_normalized_to_utc(self):
        self.assertEqual(
            collector.parse_datetime("2026-12-10T12:00:00-05:00"),
            "2026-12-10T17:00:00Z",
        )
        self.assertIsNone(collector.parse_datetime("not-a-date"))

    def test_research_page_rejects_links_outside_allowed_host(self):
        page = """
        <a href="/en/report">Cybersecurity incident report</a>
        <a href="https://attacker.example/phish">Cybersecurity incident report</a>
        <a href="javascript:alert(1)">Cybersecurity incident report</a>
        """
        source = {
            "id": "test-source",
            "name": "Test source",
            "url": "https://www.ipc.on.ca/en/whats-new",
            "source_page": "https://www.ipc.on.ca/en/whats-new",
            "allowed_host": "www.ipc.on.ca",
            "keywords": ["cybersecurity incident"],
            "category": "privacy-regulator-update",
        }
        with patch.object(collector, "fetch_bytes", return_value=page.encode()):
            records = collector.parse_research_page(source)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["url"], "https://www.ipc.on.ca/en/report")

    def test_page_enrichment_uses_metadata_and_jsonld_dates(self):
        page = """
        <html><head>
          <title>Official report</title>
          <meta property="og:description" content="A verified source summary.">
          <meta property="article:published_time" content="2026-12-10T12:00:00-05:00">
          <script type="application/ld+json">
            {"@type":"Article","headline":"Structured headline","dateModified":"2026-12-11T10:00:00Z"}
          </script>
        </head><body></body></html>
        """
        record = {"url": "https://www.ipc.on.ca/en/report", "summary": ""}
        with patch.object(collector, "fetch_bytes", return_value=page.encode()):
            result = collector.enrich_research_page(record, collector.datetime(2026, 12, 12, tzinfo=collector.timezone.utc))
        self.assertEqual(result["page_title"], "Official report")
        self.assertEqual(result["summary"], "A verified source summary.")
        self.assertEqual(result["published_at"], "2026-12-10T17:00:00Z")
        self.assertEqual(result["page_modified_at"], "2026-12-11T10:00:00Z")
        self.assertEqual(result["enrichment_status"], "complete")
        self.assertNotIn("event_start_date", result)

    def test_fetch_retries_temporary_http_errors(self):
        headers = Message()
        headers["Retry-After"] = "0"
        temporary = HTTPError("https://example.com/feed", 503, "Unavailable", headers, None)
        with patch.object(collector.urllib.request, "urlopen", side_effect=[temporary, io.BytesIO(b"ok")]) as mocked:
            with patch.object(collector.time, "sleep"):
                self.assertEqual(collector.fetch_bytes("https://example.com/feed"), b"ok")
        self.assertEqual(mocked.call_count, 2)

    def test_json_write_is_complete_and_parseable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "records.json"
            collector.write_json(path, [{"id": "example"}])
            self.assertEqual(collector.json.loads(path.read_text(encoding="utf-8")), [{"id": "example"}])
            self.assertFalse(path.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
