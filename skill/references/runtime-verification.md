# Runtime verification

Use this procedure when the user requests runtime testing or authorizes it during maintenance. Model runs can consume tokens and create session history. Use an isolated example project and state which installation route was tested.

## Test the behavior

1. Record the Codex version, installation route, and relevant source behavior. Keep source files unchanged.
2. Install the generated plugin through a local marketplace when testing plugin discovery. A copy under `.agents/skills/` tests standalone skill discovery only. Test these routes separately.
3. Run an explicit skill invocation, a natural positive prompt and a closely related negative prompt. Include representative inputs, expected outputs and observable evidence for each case. Repeat ambiguous cases when useful.
4. For workflows using agents, prefer a documented custom agent when available. Otherwise pass the complete role instructions to a general subagent. If delegation is unavailable, perform the role inline where feasible. Report which route actually ran and any loss of separate context. Do not assume a named thread proves a custom role.
5. Inspect actual tool results. A model's statement that it ran a checker or role is insufficient. Verify checker exit status and output, and correlate spawned thread IDs with role metadata when exposed. A successful spawn alone does not prove the custom role was used.
6. If command execution fails, distinguish environment failures from missing files and conversion defects. Retry after a supported environment correction if available. Keep unverified behavior marked as such.

## Evidence and reporting

Record each feature as equivalent, adapted, partial, manual, or unavailable. Separately record verification as static, runtime observed, or unverified. Equivalence requires comparison with source behavior and evidence for the relevant cases. A passing structural check is not runtime proof.

For Codex JSONL event streams, `scripts/summarize_runtime.py` provides conservative evidence summaries. A successful read-like command referencing a skill file is a signal only. Inspect its output to confirm the file was actually read. It does not prove complete workflow execution. The absence of a read event is inconclusive. If available, supply child session metadata to check the actual role. Keep logs local because they may contain private prompts and paths.

Example commands, using paths appropriate to the current installation.

    codex exec --ephemeral --json -C /path/to/example 'Use $example-skill to perform the example task.' > events.jsonl
    python3 scripts/summarize_runtime.py events.jsonl --skill example-skill

Quote prompts so the shell does not expand skill mentions. Some delegation tests require persisted sessions. Run those only with authorization and inspect only the test session's metadata. If the runtime cannot expose role metadata, report custom-role activation as unverified.

## Alternatives

Preserve inputs, outputs and decision logic in shared instructions. Document when an automatic trigger becomes an explicit invocation, when a separate agent becomes inline work, and when an external dependency is unavailable. Never silently mark an alternative as equivalent.

## Feature report template

| Source behavior | Target or alternative | Verification | Remaining difference |
| --- | --- | --- | --- |
| Automatic trigger | Explicit skill invocation | Runtime observed | Automatic selection remains unverified |
| Dedicated role | Custom agent or general subagent | Record role metadata and result | Record any missing isolation or role settings |
| Local checker | Referenced script | Record exit status and output | Mark unverified if execution failed |

## Trigger acceptance cases

Before changing a skill, write a small test matrix with the expected decision, expected skill path, and observable result. Use synthetic inputs and keep the expected answers in the review checklist, outside the prompts.

| Case | Prompt | Expected evidence |
| --- | --- | --- |
| Explicit | Invoke the named skill with a sample input | Intended installed file read successfully and expected decision |
| Natural | Ask for the same work in ordinary language | Intended installed file read successfully and same decision |
| Near miss | Ask for a related task outside the skill's scope | No observed skill read and a clean response to the requested task |
| Alternate decision | Give an input that should produce the other outcome | Intended file read and the other decision |

For example, a review skill that checks for rollback instructions should flag a note without them and accept a note with them. A capitalization-only request should bypass the review. This catches an implementation that always flags every note.

Run cases in separate fresh sessions from the same working directory, with the same installed version. Record the host version, installation route, working directory, exact test prompts and outcomes. Repeat with natural phrasing from another user and from a typical package directory when discovery is uncertain.

## Identify the file actually used

If both host copies or similarly named skills exist, inspect successful tool results for the resolved file path and the content read. Resolve relative paths against the execution working directory before comparing them. A command that mentions a path but fails does not count as a read. Keep expected markers out of prompts and avoid relying on the final answer alone.

For clients without readable tool traces, record the source as unknown and the trigger as unverified. Keep raw logs local and redact private paths or content before sharing. A single successful run establishes only the tested wording and configuration.

## Diagnose a failed case

- If only explicit invocation works, inspect the skill name, discovery location, competing skills and any truncation warnings. Retry from the usual working directory.
- If the intended file was read but the decision is wrong, compare the supplied input and decision rules before changing the name.
- If a near miss activates the skill, narrow its description and instructions using the actual boundary between tasks.
- After a targeted change, rerun all cases, including the alternate decision. Record untested cases as inconclusive.

Further reading: [Skill migration and trigger testing](https://dev.to/walse/memigrasikan-skill-claude-code-ke-codex-konversi-dan-uji-pemicu-4kki).
