import os
import tempfile
import unittest
from unittest.mock import patch

from nightfall.scope import normalize_target, normalize_scope_entry, target_in_scope, require_scope
from nightfall.store import connect
from nightfall.report import render
from nightfall.agents import verify_findings
from nightfall.llm import model_status
from nightfall import __version__


class NightfallTests(unittest.TestCase):
    def test_version_three(self):
        self.assertEqual(__version__, "3.0.0")

    def test_normalize_hostname(self):
        self.assertEqual(normalize_target("https://Example.com/path"), "example.com")

    def test_scope_exact_match(self):
        self.assertTrue(target_in_scope("lab.example", ["lab.example"]))

    def test_scope_rejects_unlisted_target(self):
        with self.assertRaises(PermissionError):
            require_scope("outside.example", ["inside.example"])

    def test_scope_accepts_explicit_cidr(self):
        self.assertTrue(target_in_scope("192.0.2.5", ["192.0.2.0/24"]))

    def test_scope_entry_preserves_cidr(self):
        self.assertEqual(normalize_scope_entry("192.0.2.0/24"), "192.0.2.0/24")

    def test_cidr_does_not_authorize_hostname(self):
        self.assertFalse(target_in_scope("lab.example", ["192.0.2.0/24"]))

    def test_sqlite_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict(os.environ, {"NIGHTFALL_HOME": folder}):
                db=connect()
                db.execute("INSERT INTO engagements(name,created_at) VALUES(?,?)",("test","now"))
                db.commit()
                self.assertEqual(db.execute("SELECT COUNT(*) FROM engagements").fetchone()[0],1)
                self.assertIn("verification_status",{x[1] for x in db.execute("PRAGMA table_info(findings)")})
                db.close()

    def test_evidence_verifier_marks_complete_record(self):
        item={"target":"lab.example","agent":"recon","title":"DNS","severity":"INFO","detail":"Resolved","evidence":"192.0.2.1","created_at":"now"}
        self.assertEqual(verify_findings([item])[0]["verification_status"],"evidence_complete")

    def test_evidence_verifier_flags_missing_evidence(self):
        item={"target":"lab.example","agent":"recon","title":"DNS","severity":"INFO","detail":"Resolved","evidence":"","created_at":"now"}
        self.assertEqual(verify_findings([item])[0]["verification_status"],"needs_human_review")

    def test_report_contains_scope_and_findings(self):
        engagement={"id":1,"name":"lab","created_at":"now","status":"active"}
        scope=[{"target":"lab.example"}]
        findings=[{"severity":"INFO","title":"DNS resolved","target":"lab.example","agent":"recon","created_at":"now","detail":"Resolved.","evidence":"192.0.2.5","verification_status":"evidence_complete"}]
        output=render(engagement,scope,findings)
        self.assertIn("lab.example",output)
        self.assertIn("DNS resolved",output)
        self.assertIn("evidence_complete",output)

    def test_ai_is_optional_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(model_status()["configured"])

    def test_local_ai_endpoint_needs_model(self):
        env={"NIGHTFALL_LLM_BASE_URL":"http://127.0.0.1:11434/v1","NIGHTFALL_LLM_MODEL":"local-model"}
        with patch.dict(os.environ,env,clear=True):
            self.assertTrue(model_status()["configured"])

    def test_hosted_ai_endpoint_needs_key_and_model(self):
        env={"NIGHTFALL_LLM_BASE_URL":"https://api.example/v1","NIGHTFALL_LLM_MODEL":"model"}
        with patch.dict(os.environ,env,clear=True):
            self.assertFalse(model_status()["configured"])


if __name__ == "__main__":
    unittest.main()
