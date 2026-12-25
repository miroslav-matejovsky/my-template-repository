# Inventory: Where Each File Goes

All 57 tracked files at commit `9666640`, with the decisions from
[open-questions.md](../open-questions.md) applied.

## Shared: stay in the root, also part of new projects

| File | Default | Change needed |
| --- | --- | --- |
| `AGENTS.md` | update | Say that project rules go to a project skill |
| `CLAUDE.md`, `.github/copilot-instructions.md` | update | None |
| `.agents/README.md` | update | Remove both skill tables and the links to `stacks/`. Each `SKILL.md` already describes itself. |
| `.mise/tasks/clean.py`, `gcpr.py`, `release.py`, `work.py` | update | None |
| `.mise/tasks/README.md` | update | Remove links to `stacks/` and `docs/`. Take over task descriptions from `docs/tooling.md`. |
| `work/README.md` and the 4 guides in `work/*/` | update | None |
| `docs/principles/*` (4 files) | keep | None |
| `LICENSE`, `.vscode/settings.json`, `.claude/skills` | keep | None |

## Moved to `stacks/common`: all `keep`

| Today | New | Reason |
| --- | --- | --- |
| `.mise/tasks/doctor.py` | `stacks/common/.mise/tasks/doctor.py` | Projects extend it. Two projects have their own version with 86 and 354 lines. |
| `.mise/config.local.toml.example` | `stacks/common/.mise/config.local.toml.example` | Projects list their own variables. |

New in `stacks/common`: `README.md`, `.todo`, `.gitignore`, `.gitattributes`,
`.mise/config.toml`, `docs/README.md`.

## Split

| Today | Result |
| --- | --- |
| `.mise/config.toml` | Python version, `TEMPLATE_REPO`, `TEMPLATE_BRANCH`, and `default` go to the shared `.mise/conf.d/00-shared.toml`. The file itself becomes tool-only. |
| `.gitignore`, `.gitattributes` | Small tool-only file in the root, `common` part, and one part per stack. |
| `.mise/tasks/update-template.py` | Same path, about 30 lines. The logic moves to the tool-only `.mise/template/update.py`. |
| `docs/tooling.md` | Tool part stays. Project part goes to `.mise/tasks/README.md`. |

## Tool only: removed from new projects

| File | Note |
| --- | --- |
| `README.md`, `.todo` | New projects get starters. |
| `.agents/skills/.gitkeep` | Keeps the folder for the `.claude/skills` link. |
| `.claude/settings.json` | Each language stack brings its own. |
| `.mise/conf.d/template.toml` | Merged into `.mise/config.toml`. |
| `.mise/template/README.md`, `check.py`, `outdated_stacks.py`, `test_template.py` | Extended with `manifest.py`, `init.py`, `update.py`. |
| `docs/README.md` | New projects get a starter that links to the principles. |
| `stacks/README.md` | Rewritten. |

## Stack files: 18 files in `stacks/<name>/`

`.claude/settings.<stack>.json` becomes `.claude/settings.json` in `go`, `elixir`, and
`astro`. `phoenix` uses the one from `elixir`. Everything else keeps its name.

| Default | Files |
| --- | --- |
| update | `.mise/conf.d/<stack>.toml`, `.mise/tasks/*.py`, `SKILL.md`, `.golangci.yml`, `biome.json` |
| keep | `.claude/settings.json`, `.go-arch-lint.yml`, and the new `.gitignore` and `.gitattributes` |
