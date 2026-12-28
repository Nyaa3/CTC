import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
claude = json.loads((root / ".claude-plugin/plugin.json").read_text())
codex = json.loads((root / ".codex-plugin/plugin.json").read_text())
assert claude["name"] == codex["name"] == "claude-to-codex"
assert claude["version"] == codex["version"]
assert (root / codex["skills"]).is_dir()
skill = root / "skills/claude-to-codex"
assert (skill / "SKILL.md").is_file()
assert (skill / "references/host-execution.md").is_file()
assert (skill / "scripts/validate_plugin.py").is_file()
print("Dual-host package structure passed.")
