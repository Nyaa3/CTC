"""Sync the packaged skill from the legacy install directory."""
import argparse
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = root / "skill"
target = root / "skills/claude-to-codex"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
if not source.is_dir():
    parser.error("canonical skill directory missing")
files = {p.relative_to(source): p for p in source.rglob("*")
         if p.is_file() and "__pycache__" not in p.parts}
existing = {p.relative_to(target) for p in target.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts}
if existing - files.keys():
    parser.error("unexpected files in generated skill; review them before syncing")
different = []
for rel, path in files.items():
    dest = target / rel
    if not dest.is_file() or dest.read_bytes() != path.read_bytes():
        different.append(str(rel))
        if not args.check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(path.read_bytes())
if args.check and different:
    parser.error("out-of-sync files: " + ", ".join(different))
print("Skill copies match." if args.check else f"Synced {len(different)} files.")
