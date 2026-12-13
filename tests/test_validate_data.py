from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_data


def valid_record():
    return {
        "id": "sample-privacy-record",
        "title": "Sample privacy disclosure",
        "organization": "Sample organization",
        "province": "Ontario",
        "incident_date": None,
        "published_at": "2026-12-01",
        "severity": "not-assessed",
        "classification": "unauthorized-access",
        "confirmation_status": "confirmed",
        "affected_count": None,
        "information_exposed": "Personal information; count not supplied.",
        "summary": "A sufficiently detailed summary of the privacy event.",
        "response": "The organization responded to the event.",
        "sources": [
            {"title": "Official source", "url": "https://example.ca/report"}
        ],
    }


class PrivacyValidationTests(unittest.TestCase):
    def validate(self, record):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "privacy_breaches.json"
            path.write_text(json.dumps([record]), encoding="utf-8")
            with patch.object(validate_data, "PRIVACY_BREACHES", path):
                return validate_data.validate_privacy_breaches()

    def test_accepts_valid_record_and_nullable_incident_date(self):
        self.assertEqual(self.validate(valid_record()), 1)

    def test_rejects_non_date_published_at(self):
        record = valid_record()
        record["published_at"] = "December 1, 2026"
        with self.assertRaises(SystemExit):
            self.validate(record)

    def test_rejects_unsafe_source_url(self):
        record = valid_record()
        record["sources"][0]["url"] = "javascript:alert(1)"
        with self.assertRaises(SystemExit):
            self.validate(record)

    def test_rejects_negative_affected_count(self):
        record = valid_record()
        record["affected_count"] = -1
        with self.assertRaises(SystemExit):
            self.validate(record)

    def test_rejects_cyber_incident_classification_without_valid_slug(self):
        record = valid_record()
        record["classification"] = "Unauthorized Access"
        with self.assertRaises(SystemExit):
            self.validate(record)


if __name__ == "__main__":
    unittest.main()
