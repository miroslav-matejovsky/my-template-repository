# Agent Skills

Project-specific skills for coding agents live in `.agents/skills/<name>/SKILL.md`.
`AGENTS.md` instructs agents to load every matching skill before reading or changing code.

## Available Skills

| Skill | Path | Trigger |
| --- | --- | --- |
| `go` | [skills/go/SKILL.md](skills/go/SKILL.md) | Reading or changing any `.go` file, `go.mod`, or linter configuration, and when a build, lint, or test run fails. |

## Writing a Skill

- Create `.agents/skills/<name>/SKILL.md` using a short, lowercase name (letters, digits, hyphens).
- Start the file with YAML frontmatter containing `name` and `description`.
- Write `description` with concrete triggers (file extensions, tools, failure modes) so agents know when to open the skill.
- Keep rules concise, actionable, and scoped to the skill's domain.
- Do not duplicate rules from `AGENTS.md`. Skills add to `AGENTS.md`; if they disagree, `AGENTS.md` wins.
- Point agents to local lookup commands (such as `go doc <package>.<Symbol>`) instead of copying upstream reference documentation.
- Update the table above when adding or removing a skill.

## Tool Discovery

Codex, GitHub Copilot, and Antigravity read `.agents/skills/`.
Claude Code reads `.claude/skills/`, which is a symlink to `../.agents/skills`.

On native Windows (outside WSL), Git only creates symlinks when Windows Developer Mode is enabled and `core.symlinks` is set to `true`:

```text
git config --global core.symlinks true
```
