import unittest
from unittest.mock import patch
from nightfall.llm import model_status


class ModelConfigTests(unittest.TestCase):
    def test_ai_is_optional_by_default(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertFalse(model_status()["configured"])

    def test_local_openai_compatible_endpoint_needs_model(self):
        env={"NIGHTFALL_LLM_BASE_URL":"http://127.0.0.1:11434/v1","NIGHTFALL_LLM_MODEL":"local-model"}
        with patch.dict("os.environ", env, clear=True):
            self.assertTrue(model_status()["configured"])

    def test_hosted_endpoint_needs_key_and_model(self):
        env={"NIGHTFALL_LLM_BASE_URL":"https://api.example/v1","NIGHTFALL_LLM_MODEL":"model"}
        with patch.dict("os.environ", env, clear=True):
            self.assertFalse(model_status()["configured"])


if __name__ == "__main__":
    unittest.main()
