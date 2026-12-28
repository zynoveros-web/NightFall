import os
import tempfile
import unittest
from unittest.mock import patch

from nightfall.agent_runtime import _run_tool, _tool_schemas


class AgentRuntimeTests(unittest.TestCase):
    def test_tool_surface_is_bounded(self):
        names = {item["function"]["name"] for item in _tool_schemas()}
        self.assertEqual(names, {
            "get_approved_scope", "inspect_local_device", "inspect_local_network",
            "assess_approved_target", "read_findings", "write_report"
        })
        self.assertNotIn("shell", names)
        self.assertNotIn("execute_command", names)

    def test_assessment_requires_operator_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict(os.environ, {"NIGHTFALL_HOME": folder}):
                from nightfall.store import connect
                db = connect()
                db.execute("INSERT INTO engagements(name,created_at) VALUES(?,?)", ("lab", "now"))
                db.execute("INSERT INTO scope(engagement_id,target,added_at) VALUES(1,?,?)", ("lab.example", "now"))
                db.commit()
                db.close()
                result = _run_tool("assess_approved_target", {"target": "lab.example"}, 1, False)
                self.assertTrue(result["blocked"])
                self.assertIn("approval", result["reason"].lower())

    def test_unknown_tool_is_not_executed(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict(os.environ, {"NIGHTFALL_HOME": folder}):
                from nightfall.store import connect
                db = connect()
                db.execute("INSERT INTO engagements(name,created_at) VALUES(?,?)", ("lab", "now"))
                db.commit()
                db.close()
                self.assertIn("error", _run_tool("run_shell", {"command": "id"}, 1, True))


if __name__ == "__main__":
    unittest.main()
