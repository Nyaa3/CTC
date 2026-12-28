# CTC — Adaptive skills for plugins, skills, commands & agents Converter

Convert Claude Code plugins and skills to Codex with a reusable Codex skill. The converter maps commands, agent instructions and MCP configuration, preserves existing Codex integrations where possible, and documents gaps in functional equivalence.

Use it when migrating a local Claude Code plugin to Codex or comparing Claude and Codex skill behavior. The output is a new folder for review; runtime equivalence requires testing.

## Features

- Inventories manifests, commands, agents, skills, MCP configuration, hooks, and supporting files.
- Converts commands to skills and adapts reusable agent instructions.
- Creates .codex-plugin/plugin.json and maps supported MCP settings.
- Writes to a new folder and documents compatibility gaps in CONVERSION.md.
- Performs static validation and guides diagnosis and regression testing after failures.
- Guides optional runtime checks, delegation alternatives, and evidence-based reporting.

## Claude Code and Codex support

The same Claude-to-Codex conversion workflow can be run from either host. The repository includes separate plugin manifests and a shared set of instructions. This does not convert Codex plugins back to Claude.

For Claude Code, load the repository as a local plugin:

```bash
claude --plugin-dir /absolute/path/to/claude-to-codex
```

Then invoke `/claude-to-codex:claude-to-codex Convert ./my-claude-plugin to Codex`.
For Codex, use the installation below and invoke `$claude-to-codex`.

The `skill/` directory is the canonical source for the standalone installation. After editing it, run `python3 scripts/sync_skill.py` to refresh the packaged copy in `skills/claude-to-codex/`. Run `python3 scripts/sync_skill.py --check` and `python3 tests/validate_dual_host.py` to verify the package. Live parity still requires testing on both hosts.

## Installation

Clone the repository and copy the skill into your target project's skills directory. On Linux or macOS, run from the target project:

```bash
git clone https://github.com/Nyaa3/claude-to-codex.git /tmp/claude-to-codex
mkdir -p .agents/skills
cp -R /tmp/claude-to-codex/skill .agents/skills/claude-to-codex
```

On Windows, copy the repository's skill folder to .agents/skills/claude-to-codex in your project. Start a new Codex session if the skill is not listed yet.

## Usage

In Codex, provide the source plugin path:

```text
$claude-to-codex Convert ./my-claude-plugin to Codex
```

By default, the output is a sibling folder named my-claude-plugin-codex. Review CONVERSION.md for unsupported features and manual checks.

## Example migration

1. Open the target project in Codex and install the skill as shown above.
2. Provide the local path to the Claude Code plugin.
3. Review the generated Codex plugin and `CONVERSION.md` for changes, alternatives and unverified behavior.
4. Run the static validator and test representative prompts in Codex.

The converter adapts Claude slash commands to Codex skills, compares agent delegation options and reports host-specific differences. Existing dual-host integrations should be inspected before rewriting.

## Evaluation and validation

The skill guides Codex to diagnose failures, repair the output, and rerun checks. When maintaining the skill, changes to instructions or the validator should be backed by reproducible cases. Permanent changes require write access to the skill. The skill does not run in the background.

Run the static validator with Python 3.9 or later:

```bash
python3 .agents/skills/claude-to-codex/scripts/validate_plugin.py ./my-claude-plugin-codex
```

Static validation does not verify runtime behavior. Review the converted instructions and MCP configuration before use. Hooks and unsupported features are recorded for review.

## Runtime verification

When authorized, test explicit and natural skill triggers in an isolated project. Check a related negative prompt and inspect actual command results. Marketplace installation and standalone skill discovery are separate checks.

Codex JSONL output can be summarized with

```bash
python3 .agents/skills/claude-to-codex/scripts/summarize_runtime.py events.jsonl --skill example-skill
```

The summary reports observable signals. A successful turn alone does not establish equivalence. For custom agents, correlate child session metadata using `--child-metadata` and `--expected-role` when available. See [runtime verification](skill/references/runtime-verification.md) for limitations and alternatives. Logs may contain private information. Model runs can consume tokens.

Run regression tests from the repository with

```bash
python3 -m unittest discover -s skill/tests
```

## Structure

```text
skill/
├── SKILL.md
├── references/
│   ├── mapping.md
│   ├── feedback.md
│   ├── cross-host-design.md
│   ├── runtime-verification.md\n│   ├── plugin-fundamentals.md\n│   └── skill-portability.md
├── scripts/
│   ├── validate_plugin.py
│   └── summarize_runtime.py
└── tests/
```

## Licensing

Code and skill files are licensed under the [MIT License](LICENSE). The README is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [LICENSE-DOCS.md](LICENSE-DOCS.md) for attribution guidance.
