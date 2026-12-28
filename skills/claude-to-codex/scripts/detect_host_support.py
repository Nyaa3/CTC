"""Inspect plugin integration declarations without executing plugin code."""
import argparse
import json
from pathlib import Path

MANIFESTS = {"claude": ".claude-plugin/plugin.json", "codex": ".codex-plugin/plugin.json"}


def local_path(root, value, problems):
    if not isinstance(value, str) or not value or chr(0) in value:
        problems.append("Expected a nonempty relative path")
        return None
    path = Path(value)
    if path.is_absolute():
        problems.append(f"Absolute reference requires review: {value}")
        return None
    try:
        resolved = (root / path).resolve()
        resolved.relative_to(root)
    except (ValueError, OSError, RuntimeError):
        problems.append(f"Reference outside plugin or unresolved: {value}")
        return None
    if not resolved.exists():
        problems.append(f"Missing reference: {value}")
        return None
    return resolved


def read_manifest(root, host, problems):
    path = root / MANIFESTS[host]
    if not path.exists():
        return None
    try:
        path.resolve().relative_to(root)
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("name"), str) or not data["name"].strip():
            raise ValueError("missing name or invalid object")
        return data
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        problems.append(f"{MANIFESTS[host]}: {exc}")
        return None


def portable_manifest(root, problems):
    path = root / "plugin.json"
    if not path.is_file():
        return None
    try:
        path.resolve().relative_to(root)
        data = json.loads(path.read_text(encoding="utf-8"))
        schema = data.get("$schema", "") if isinstance(data, dict) else ""
        if not isinstance(schema, str) or not schema.startswith("https://agent-plugins.org/schemas/"):
            return None
        if not schema.endswith("/plugin.schema.json"):
            return None
        if not isinstance(data.get("name"), str) or not data["name"].strip():
            raise ValueError("missing plugin name")
        return data
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        problems.append(f"plugin.json: {exc}")
        return None


def references(root, value, problems):
    if isinstance(value, str):
        values = [value]
    elif isinstance(value, list):
        values = value
    else:
        problems.append("Expected a path or list of paths")
        return []
    return [p for v in values if (p := local_path(root, v, problems)) is not None]


def skill_files(root, values, problems):
    found = set()
    for path in references(root, values, problems):
        candidates = [path] if path.is_file() else path.rglob("SKILL.md")
        for candidate in candidates:
            if candidate.name != "SKILL.md" or not candidate.is_file():
                continue
            try:
                candidate.resolve().relative_to(root)
            except (ValueError, OSError, RuntimeError):
                problems.append("Skill reference outside plugin")
                continue
            found.add(candidate.resolve().relative_to(root).as_posix())
    return found


def inspect(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Plugin directory does not exist")
    problems = []
    manifests = {h: read_manifest(root, h, problems) for h in MANIFESTS}
    portable = portable_manifest(root, problems)
    target_format = "codex_compatibility" if manifests["codex"] is not None else None
    if portable is not None:
        if manifests["codex"] is not None:
            problems.append("Both portable and Codex compatibility manifests exist; verify precedence")
        else:
            manifests["codex"] = portable
            target_format = "portable"
    source = manifests["claude"] or {}
    target = manifests["codex"] or {}
    skills = {}
    for host, manifest in manifests.items():
        if manifest is None:
            skills[host] = set()
            continue
        paths = manifest.get("skills")
        if paths is None:
            conventional = host == "claude" or (host == "codex" and target_format == "portable")
            paths = ["./skills/"] if conventional and (root / "skills").is_dir() else []
        elif isinstance(paths, str):
            paths = [paths]
        elif not isinstance(paths, list):
            problems.append(f"{host} skills has an unknown format")
            paths = []
        skills[host] = skill_files(root, paths, problems)

    components = []
    for path in sorted(skills["claude"]):
        shared = path in skills["codex"]
        components.append({"kind": "skill", "path": path,
                           "action": "preserve_shared" if shared else "adapt_or_register"})
    for path in sorted(skills["codex"] - skills["claude"]):
        components.append({"kind": "target_skill", "path": path, "action": "preserve_target"})
    for kind in ("commands", "agents", "hooks", "mcpServers"):
        value = source.get(kind)
        present = value is not None and value != {} and value != []
        conventional = {"commands": "commands", "agents": "agents", "hooks": "hooks",
                        "mcpServers": ".mcp.json"}[kind]
        if present and isinstance(value, (str, list)):
            references(root, value, problems)
        if present or (root / conventional).exists():
            components.append({"kind": kind, "path": conventional if not present else f"{MANIFESTS['claude']}:{kind}",
                               "action": "compare_contract"})
    for kind in ("hooks", "mcpServers"):
        value = target.get(kind)
        if isinstance(value, (str, list)):
            references(root, value, problems)
        elif value is not None and not isinstance(value, dict):
            problems.append(f"codex {kind} has an unknown format")

    if problems:
        strategy = "needs_review"
    elif manifests["claude"] is None:
        strategy = "source_unconfirmed"
    elif manifests["codex"] is None:
        strategy = "adapt_to_target"
    elif not components:
        strategy = "needs_review"
    elif all(c["action"] in ("preserve_shared", "preserve_target") for c in components):
        strategy = "preserve_native_candidate"
    else:
        strategy = "complete_existing_integration"
    return {"strategy": strategy, "target_format": target_format,
            "manifests": {h: m is not None for h, m in manifests.items()},
            "components": components, "findings": problems, "verification": "static_only",
            "note": "Declarations and shared paths do not establish runtime equivalence."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.plugin), indent=2))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
