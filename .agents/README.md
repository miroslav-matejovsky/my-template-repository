# Agent Skills

Skills for coding agents live in `.agents/skills/<name>/SKILL.md`. `AGENTS.md` instructs
agents to load every matching skill before reading or changing code. The `description` in
each `SKILL.md` says when to use it.

## Writing a Skill

- Create `.agents/skills/<name>/SKILL.md` using a short, lowercase name (letters, digits, hyphens).
- Start the file with YAML frontmatter containing `name` and `description`.
- Write `description` with concrete triggers (file extensions, tools, failure modes) so agents know when to open the skill.
- Keep rules concise, actionable, and scoped to the skill's domain.
- Do not duplicate rules from `AGENTS.md`. Skills add to `AGENTS.md`; if they disagree, `AGENTS.md` wins.
- Point agents to local lookup commands (such as `go doc`, `IEx.Helpers.h`, or local `node_modules` types) instead of copying upstream reference documentation.

## Tool Discovery

Codex, GitHub Copilot, and Antigravity read `.agents/skills/`.
Claude Code reads `.claude/skills/`, which is a symlink to `../.agents/skills`.

On native Windows (outside WSL), Git only creates symlinks when Windows Developer Mode is enabled and `core.symlinks` is set to `true`:

```text
git config --global core.symlinks true
```
