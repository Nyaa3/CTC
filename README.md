# CTC

Adaptive skills for Claude Code and Codex. CTC helps you migrate Claude Code plugins to Codex while running the conversion workflow in either host.

## Host and conversion direction

| Host | Run CTC | Current conversion direction |
| --- | --- | --- |
| Claude Code | Load the local plugin and invoke its skill | Claude Code → Codex |
| Codex | Install the standalone skill and invoke it | Claude Code → Codex |

The host running CTC and the target of the conversion are separate choices. Both hosts use the shared skill instructions. Codex → Claude conversion is not implemented yet.

## Getting started

Clone the repository once, then follow the instructions for your host.

```bash
git clone https://github.com/Nyaa3/CTC.git
```

### Claude Code

From the directory containing the clone, start Claude Code with the local plugin:

```bash
claude --plugin-dir "$(pwd)/CTC"
```

In Claude Code, invoke the plugin skill with your source path:

```text
/claude-to-codex:claude-to-codex Convert ./my-claude-plugin to Codex
```

### Codex

From your target project, copy the standalone skill from the cloned repository. Replace the source path with the location of your clone.

```bash
mkdir -p .agents/skills
cp -R /absolute/path/to/CTC/skill .agents/skills/claude-to-codex
```

Start a new Codex session if the skill is not listed, then invoke it.

```text
$claude-to-codex Convert ./my-claude-plugin to Codex
```

## What the workflow does

- Inventories plugin manifests, commands, agents, skills, MCP configuration, hooks and supporting files.
- Maps commands to skills and adapts reusable agent instructions, preserving behavior where possible.
- Creates `.codex-plugin/plugin.json` and adapts supported MCP settings.
- Preserves existing integrations where possible and records unsupported features and alternatives in `CONVERSION.md`.
- Writes a new output folder, normally `my-claude-plugin-codex`, and performs static validation.

The source plugin is left unchanged. Review the output and its conversion report before use. Hooks, delegation, permissions and host-specific tools may need manual adaptation.

## Verification on either host

From the CTC repository root, run the static validator with Python 3.9 or later:

```bash
python3 skill/scripts/validate_plugin.py /absolute/path/to/my-claude-plugin-codex
```

Static checks do not establish runtime equivalence. When authorized, test representative explicit and natural prompts in the target host, check a related negative prompt, and inspect actual tool results. Record unavailable checks as inconclusive.

Codex JSONL events can be summarized with:

```bash
python3 skill/scripts/summarize_runtime.py events.jsonl --skill example-skill
```

For custom agents, correlate child session metadata using `--child-metadata` and `--expected-role` when available. On Claude Code, record observed tool results using the [host execution guide](skill/references/host-execution.md). Codex event summaries cannot establish Claude runtime behavior. Logs may contain private information and model runs can consume tokens.

See [runtime verification](skill/references/runtime-verification.md) for limitations and alternatives.

## Maintaining the shared skill

The canonical standalone source is `skill/`. The Codex package uses the synchronized copy in `skills/claude-to-codex/`. Claude Code loads the repository through `.claude-plugin/plugin.json`, and Codex uses `.codex-plugin/plugin.json`.

After editing the shared skill, run from the repository root:

```bash
python3 scripts/sync_skill.py
python3 scripts/sync_skill.py --check
python3 tests/validate_dual_host.py
python3 -m unittest discover -s skill/tests
```

Use reproducible failures to improve mappings, instructions and regression tests. The skill does not run in the background. Live behavior still needs verification on each host.

## Report a problem

If CTC fails, produces an incomplete conversion, or behaves differently than expected, please [contact the maintainer through GitHub Issues](https://github.com/Nyaa3/CTC/issues/new). Your report helps improve CTC.

Include the host and version, CTC revision, a minimal reproduction, expected and actual behavior, and any relevant validation results. Share only logs you are comfortable making public. Remove credentials, private paths and project details first. Issues are public.

## Licensing

Code and skill files are licensed under the [MIT License](LICENSE). This README is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [LICENSE-DOCS.md](LICENSE-DOCS.md) for attribution guidance.
