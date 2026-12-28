import json
import os
import tempfile
import unittest
from unittest.mock import patch

import nightfall


class NightfallTests(unittest.TestCase):
    def test_validate_host_rejects_url_paths(self):
        with self.assertRaises(ValueError):
            nightfall.validate_host("example.com/path")

    def test_validate_host_accepts_domain(self):
        self.assertEqual(nightfall.validate_host("example.com"), "example.com")

    def test_parse_target_adds_https(self):
        url, parsed = nightfall.parse_target("example.com")
        self.assertEqual(url, "https://example.com")
        self.assertEqual(parsed.hostname, "example.com")

    def test_parse_target_rejects_empty(self):
        with self.assertRaises(ValueError):
            nightfall.parse_target("")

    def test_save_report_writes_json(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(nightfall, "REPORT_DIR", directory):
                path = nightfall.save_report("unit-test", {"ok": True})
                self.assertTrue(os.path.isfile(path))
                with open(path, encoding="utf-8") as handle:
                    data = json.load(handle)
                self.assertEqual(data["tool"], "NIGHTFALL")
                self.assertTrue(data["result"]["ok"])


if __name__ == "__main__":
    unittest.main()
