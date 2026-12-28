# Running the converter on either host

The conversion direction remains Claude Code to Codex regardless of which host runs the skill.

## Shared workflow

Read the source as data, inventory features, preserve working integrations and write a new output folder. Validate the generated package, compare behavior and report remaining gaps. Resolve scripts and references relative to the installed SKILL.md directory. Use the same Python scripts on either host when Python is available.

## Claude Code

Invoke the installed plugin skill through its namespaced slash command. Interpret the text after the command as the source path and options. Use available Claude tools for file operations. Where delegation is needed, use an available Claude subagent and provide the task and role instructions. Wait for the result and incorporate it. If delegation is unavailable, perform the role inline and record the difference.

Use Claude's available execution evidence for verification. The Codex JSONL summarizer is specific to Codex events and cannot establish Claude runtime behavior. Record observed tool results and any missing checks in the report.

## Codex

Invoke the installed skill using the Codex skill picker or a dollar-prefixed skill name. Parse the following text as the source path and options. Use available Codex tools. Prefer an available custom agent, then a general subagent with the role instructions, then inline execution. Record which route ran.

Use scripts/summarize_runtime.py for Codex JSONL evidence when available. A successful turn does not prove all checks ran.

## Shared limits

Do not assume a host-specific tool name, model selector or permission setting works on the other host. If the current host is unclear, use the shared workflow and ask only when a host-specific action is necessary. Report unavailable tools, unverified checks and differences in timing or isolation.
