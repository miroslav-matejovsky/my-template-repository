# Agent Skills

Project-specific skills for coding agents live in `.agents/skills/<name>/SKILL.md`.
`AGENTS.md` instructs agents to load every matching skill before reading or changing code.

In this template repository, language and framework skills are packaged inside `stacks/`
until copied into a new project (see [`stacks/README.md`](../stacks/README.md)). Update
the Active Skills table below after copying a stack into your project.

## Active Skills

| Skill | Path | Trigger |
| --- | --- | --- |
| _(none active in template repo)_ | - | Copy a stack from `stacks/` to activate its skill(s). |

## Available Stack Skills

| Skill | Source | Trigger |
| --- | --- | --- |
| `go` | [`stacks/go/.agents/skills/go/SKILL.md`](../stacks/go/.agents/skills/go/SKILL.md) | Reading or changing any `.go` file, `go.mod`, or linter configuration, and when a build, lint, or test run fails. |
| `elixir` | [`stacks/elixir/.agents/skills/elixir/SKILL.md`](../stacks/elixir/.agents/skills/elixir/SKILL.md) | Reading or changing any `.ex`, `.exs`, `mix.exs`, `.formatter.exs`, or `.credo.exs` file, and when a compile, lint, or test run fails. |
| `phoenix` | [`stacks/phoenix/.agents/skills/phoenix/SKILL.md`](../stacks/phoenix/.agents/skills/phoenix/SKILL.md) | Reading or changing Phoenix web files (`lib/*_web/**`, `*.heex`, `router.ex`, `endpoint.ex`), Ecto schemas/migrations (`priv/repo/**`), or Phoenix config files. |
| `astro` | [`stacks/astro/.agents/skills/astro/SKILL.md`](../stacks/astro/.agents/skills/astro/SKILL.md) | Reading or changing any `.astro`, `astro.config.*`, `package.json`, `biome.json`, `tsconfig.json`, `vitest.config.*`, or `src/**/*.{ts,tsx,js,jsx,css}` file, and when a build, lint, typecheck, or test run fails. |

## Writing a Skill

- Create `.agents/skills/<name>/SKILL.md` using a short, lowercase name (letters, digits, hyphens).
- Start the file with YAML frontmatter containing `name` and `description`.
- Write `description` with concrete triggers (file extensions, tools, failure modes) so agents know when to open the skill.
- Keep rules concise, actionable, and scoped to the skill's domain.
- Do not duplicate rules from `AGENTS.md`. Skills add to `AGENTS.md`; if they disagree, `AGENTS.md` wins.
- Point agents to local lookup commands (such as `go doc`, `IEx.Helpers.h`, or local `node_modules` types) instead of copying upstream reference documentation.
- Update the Active Skills table above when adding or removing a skill.

## Tool Discovery

Codex, GitHub Copilot, and Antigravity read `.agents/skills/`.
Claude Code reads `.claude/skills/`, which is a symlink to `../.agents/skills`.

On native Windows (outside WSL), Git only creates symlinks when Windows Developer Mode is enabled and `core.symlinks` is set to `true`:

```text
git config --global core.symlinks true
```
