import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from detect_host_support import inspect


class DetectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, path, content):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")

    def manifest(self, host, **fields):
        self.write(f".{host}-plugin/plugin.json", json.dumps({"name": "example", **fields}))

    def shared(self):
        self.write("skills/plan/SKILL.md", "---\nname: plan\ndescription: Plan work\n---\n")
        self.manifest("claude", skills=["./skills/"])
        self.manifest("codex", skills="./skills/")

    def test_shared_skill_is_candidate_not_runtime_proof(self):
        self.shared()
        result = inspect(self.root)
        self.assertEqual(result["strategy"], "preserve_native_candidate")
        self.assertEqual(result["verification"], "static_only")
        self.assertEqual(result["components"][0]["action"], "preserve_shared")

    def test_partial_keeps_shared_and_flags_commands(self):
        self.shared()
        self.write("commands/plan.md", "Plan work")
        result = inspect(self.root)
        self.assertEqual(result["strategy"], "complete_existing_integration")
        self.assertIn("preserve_shared", [c["action"] for c in result["components"]])
        self.assertIn("compare_contract", [c["action"] for c in result["components"]])

    def test_claude_only(self):
        self.manifest("claude")
        self.write("skills/plan/SKILL.md", "Plan")
        self.assertEqual(inspect(self.root)["strategy"], "adapt_to_target")

    def test_codex_only_does_not_claim_claude_support(self):
        self.manifest("codex", skills="./skills/")
        self.write("skills/plan/SKILL.md", "Plan")
        self.assertEqual(inspect(self.root)["strategy"], "source_unconfirmed")

    def test_portable_manifest_discovers_conventional_skills(self):
        self.manifest("claude")
        self.write("plugin.json", json.dumps({
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name": "example"}))
        self.write("skills/plan/SKILL.md", "Plan")
        result = inspect(self.root)
        self.assertEqual(result["target_format"], "portable")
        self.assertEqual(result["strategy"], "preserve_native_candidate")

    def test_two_target_formats_require_review(self):
        self.shared()
        self.write("plugin.json", json.dumps({
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name": "example"}))
        self.assertEqual(inspect(self.root)["strategy"], "needs_review")

    def test_unrelated_root_manifest_is_not_codex(self):
        self.manifest("claude")
        self.write("plugin.json", '{"name": "unrelated"}')
        self.assertEqual(inspect(self.root)["strategy"], "adapt_to_target")

    def test_missing_reference_requires_review(self):
        self.shared()
        self.manifest("codex", skills="./missing/")
        result = inspect(self.root)
        self.assertEqual(result["strategy"], "needs_review")
        self.assertTrue(result["findings"])

    def test_invalid_manifest_requires_review(self):
        self.write(".codex-plugin/plugin.json", "{")
        self.manifest("claude")
        self.assertEqual(inspect(self.root)["strategy"], "needs_review")

    def test_external_reference_requires_review(self):
        self.manifest("claude", skills="../")
        self.manifest("codex")
        self.assertEqual(inspect(self.root)["strategy"], "needs_review")

    def test_different_skill_roots_do_not_prove_equivalence(self):
        self.manifest("claude", skills="./claude-skills/")
        self.manifest("codex", skills="./codex-skills/")
        self.write("claude-skills/plan/SKILL.md", "Plan")
        self.write("codex-skills/plan/SKILL.md", "Plan")
        self.assertEqual(inspect(self.root)["strategy"], "complete_existing_integration")

    def test_cli_outputs_json(self):
        self.shared()
        script = Path(__file__).resolve().parents[1] / "scripts" / "detect_host_support.py"
        result = subprocess.run([sys.executable, str(script), str(self.root)],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["strategy"], "preserve_native_candidate")


if __name__ == "__main__":
    unittest.main()
