# Skill portability between Claude Code and Codex

## Shared foundation

Both hosts use a SKILL.md with YAML frontmatter and Markdown instructions. Keep focused instructions, scripts, references and assets together. Use a descriptive directory name, name and description. The description should explain when the skill applies and when a similar request should skip it.

## Differences to map

| Claude Code | Codex | Conversion approach |
| --- | --- | --- |
| .claude/skills/ or plugin skills | .agents/skills/ for local discovery or a plugin skills directory | Preserve resources and verify the installed path. |
| /skill or /plugin:skill | $skill in Codex, or the skill picker | Update examples and cross-skill references. Preserve argument meaning in plain instructions. |
| disable-model-invocation | agents/openai.yaml policy.allow_implicit_invocation | Invert the boolean when preserving explicit-only invocation. Test both direct and natural prompts. |
| user-invocable | No direct equivalent established | Document background-only intent; do not claim that explicit invocation is hidden. |
| argument-hint, arguments and substitutions | No direct portable substitution contract | Explain how to parse the user's supplied text and defaults. Test omitted and multiple arguments. |
| context: fork and agent | Custom agents or delegation in the workflow | Preserve role instructions and result handoffs. Document any loss of separate context or automatic dispatch. |
| model, effort and host-specific tools | Host-dependent settings and available tools | Compare supported capabilities. Record changes to model selection or tool behavior. |
| paths and dynamic context commands | Host-specific activation and preprocessing | Check timing and supported behavior. Use explicit reads or an appropriate documented alternative when needed. |
| skill frontmatter hooks | Host-specific lifecycle configuration | Compare event and input/output contracts before mapping. Do not assume the same event name means identical behavior. |

Claude Code accepts many optional fields. Codex requires name and description in SKILL.md and supports optional agents/openai.yaml for presentation, invocation policy and dependencies. Check the target version and surface before mapping fields. A display label does not control invocation.

## Procedure

1. Inventory the original frontmatter, body and referenced files. Record fields that affect selection, execution or outputs.
2. Preserve portable instructions. Adapt only host-specific behavior. Keep source and target field values in the conversion report when behavior changes.
3. For an explicit-only skill, map disable-model-invocation: true to policy.allow_implicit_invocation: false in agents/openai.yaml. Check the source default before generating policy.
4. Replace positional substitutions with clear input rules. Map forked execution to a supported delegation workflow and report differences.
5. Verify names, links, installed resources, explicit invocation and natural positive and negative prompts. Record static checks separately from actual host runs.

## Version and evidence

Codex CLI 0.176.0 and later default to omitting descriptions from the initial skill list. Descriptive names can help selection. Verify current behavior on the target client. A matching description alone does not prove automatic activation.

## Official references

- [Claude skill configuration](https://code.claude.com/docs/en/skills)
- [Codex skill configuration](https://learn.chatgpt.com/docs/build-skills)
