import os, tempfile, unittest
from unittest.mock import patch
from nightfall.agent_runtime import _run_tool, _tool_schemas, run_local_agent_team
class AgentRuntimeTests(unittest.TestCase):
    def _workspace(self):
        from nightfall.store import connect
        db=connect()
        db.execute("INSERT INTO engagements(name,created_at) VALUES(?,?)",("lab","now"))
        db.execute("INSERT INTO scope(engagement_id,target,added_at) VALUES(1,?,?)",("lab.example","now"))
        db.commit(); db.close()
    def test_tool_surface_is_bounded(self):
        names={x["function"]["name"] for x in _tool_schemas()}
        self.assertEqual(names,{"get_approved_scope","inspect_local_device","inspect_local_network","assess_approved_target","read_findings","write_report"})
        self.assertNotIn("shell",names)
    def test_assessment_requires_operator_approval(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{"NIGHTFALL_HOME":folder}):
            self._workspace(); result=_run_tool("assess_approved_target",{"target":"lab.example"},1,False)
            self.assertTrue(result["blocked"]); self.assertIn("approval",result["reason"].lower())
    def test_unknown_tool_is_not_executed(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{"NIGHTFALL_HOME":folder}):
            self._workspace(); self.assertIn("error",_run_tool("run_shell",{"command":"id"},1,True))
    def test_local_team_runs_without_model_or_api(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{"NIGHTFALL_HOME":folder}):
            self._workspace(); result=run_local_agent_team(1,"Review device posture, network, and existing findings")
            names={x.get("name") for x in result}
            self.assertTrue({"blue_cell_agent","network_agent","finding_verifier"}.issubset(names))
            self.assertEqual(result[-1]["type"],"final")
if __name__=="__main__": unittest.main()
