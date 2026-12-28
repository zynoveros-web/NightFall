import json
import os
import tempfile
import unittest
from unittest.mock import patch

from nightfall.scope import normalize_target, target_in_scope, require_scope
from nightfall.store import connect
from nightfall.report import render
from nightfall import __version__


class NightfallTests(unittest.TestCase):
    def test_version_two(self):
        self.assertEqual(__version__, "2.0.0")

    def test_normalize_hostname(self):
        self.assertEqual(normalize_target("https://Example.com/path"), "example.com")

    def test_scope_exact_match(self):
        self.assertTrue(target_in_scope("lab.example", ["lab.example"]))

    def test_scope_rejects_unlisted_target(self):
        with self.assertRaises(PermissionError):
            require_scope("outside.example", ["inside.example"])

    def test_scope_accepts_explicit_cidr(self):
        self.assertTrue(target_in_scope("192.0.2.5", ["192.0.2.0/24"]))

    def test_sqlite_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict(os.environ, {"NIGHTFALL_HOME": folder}):
                db=connect()
                db.execute("INSERT INTO engagements(name,created_at) VALUES(?,?)",("test","now"))
                db.commit()
                self.assertEqual(db.execute("SELECT COUNT(*) FROM engagements").fetchone()[0],1)
                db.close()

    def test_report_contains_scope_and_findings(self):
        engagement={"id":1,"name":"lab","created_at":"now","status":"active"}
        scope=[{"target":"lab.example"}]
        findings=[{"severity":"INFO","title":"DNS resolved","target":"lab.example","agent":"recon","created_at":"now","detail":"Resolved.","evidence":"192.0.2.5"}]
        output=render(engagement,scope,findings)
        self.assertIn("lab.example",output)
        self.assertIn("DNS resolved",output)


if __name__ == "__main__":
    unittest.main()
