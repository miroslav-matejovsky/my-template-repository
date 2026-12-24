# Repository Inventory and Tooling Evidence

Point-in-time factual evidence gathered on 2026-12-24 at commit `1eb2b40`
(branch `mirmat-wip`; `origin/main` is at `5e1f128`).

## 1. Repository Size and Layout

Measured directly against the working tree (excluding `.git` and `__pycache__`):

| Area | Files | Size (bytes) |
| --- | ---: | ---: |
| `dev/` | 9 | 12,050 |
| `.agents/` | 2 | 2,865 |
| `stacks/` | 19 | 23,177 |
| `.mise/` | 13 | 42,228 |
| Total working tree | 55 | 120,654 |
| `.git` directory | - | ~972 KB |

Observed local tooling versions:

- `mise`: `2026.12.15` (linux-x64)
- `git`: `2.43.0`
- `python` (managed by mise): `3.15.3`
- Configured `origin` remote: `git@github.com:miroslav-matejovsky/template-repository.git`

## 2. Inventory of `dev/`

Every file currently under `dev/` in the template repository:

| Path | Content type | Project-specific data in derived projects? |
| --- | --- | --- |
| `dev/README.md` | Pure guide and folder table | No |
| `dev/plans/README.md` | Pure guide, step contract, rules | No |
| `dev/studies/README.md` | Pure guide and folder layout | No |
| `dev/backlog/README.md` | Guide + `## Top five next-work items` and `## Index` tables | Yes (edited per project) |
| `dev/issues/README.md` | Guide + `## Open issues` section | Yes (edited per project) |
| `dev/principles/README.md` | Guide + principle summary table | Yes (if project adds custom principles) |
| `dev/principles/configuration.md` | Shared principle | Usually no |
| `dev/principles/evidence.md` | Shared principle | Usually no |
| `dev/principles/experimentation.md` | Shared principle | Usually no |

Additional observation:

- The template repository uses `dev/` for its own working records as well (for example,
  this study lives at `dev/studies/update/`). Once merged to `main`, those template
  working records exist in `main` under `dev/studies/`, and future template plans,
  issues, or backlog items may exist under `dev/plans/`, `dev/issues/`, and `dev/backlog/`.
- `.mise/tasks/dev.py` scans `plans`, `studies`, `issues`, `backlog`, and `principles`,
  skipping `README.md` and dotfiles, and reads YAML front matter (`severity`, `status`,
  `kind`, `complexity`, `value`, `effort`) and H1 headings to list items dynamically.

## 3. Inventory of Agent Skills and Agent Configuration

In the template repository:

| Path | Role |
| --- | --- |
| `.agents/README.md` | Skill guide, Active Skills table (placeholder), Available Stack Skills table (links to `stacks/`), tool discovery |
| `.agents/skills/.gitkeep` | Empty placeholder; no active skills in template root |
| `.claude/skills` | Relative symlink to `../.agents/skills` |
| `AGENTS.md` | Shared coding-agent rules; includes: "When you are corrected on a convention, propose the correction for the matching skill." |
| `CLAUDE.md` | Single-line pointer `@AGENTS.md` |
| `.github/copilot-instructions.md` | Single-line pointer `@AGENTS.md` |
| `stacks/go/.agents/skills/go/SKILL.md` | Go language skill |
| `stacks/elixir/.agents/skills/elixir/SKILL.md` | Elixir language skill |
| `stacks/phoenix/.agents/skills/phoenix/SKILL.md` | Phoenix framework skill (overlay on `elixir`) |
| `stacks/astro/.agents/skills/astro/SKILL.md` | Astro framework / TypeScript skill |

Derived-project setup (from `README.md` and `stacks/README.md`):

1. Copy one or more stacks into repository root (`cp -a stacks/<name>/. .`).
   Skills move from `stacks/<stack>/.agents/skills/<name>/` to `.agents/skills/<name>/`.
2. Delete `stacks/`, `.mise/conf.d/template.toml`, and `.mise/template/`.
3. Update `.agents/README.md` with the project's Active Skills table.
4. Derived projects may also add custom project-specific skills under
   `.agents/skills/<custom-name>/SKILL.md` (documented in `.agents/README.md`).

## 4. Tooling and Repository Constraints

Observed in `.mise/`, `docs/tooling.md`, `.gitattributes`, and git history:

- **Python runtime**: `.mise/config.toml` pins `python = "3.15.3"` as the core runtime
  for task scripts. All task scripts use only the Python standard library and must work
  on Windows, Linux, and macOS (`docs/tooling.md`).
- **Local-only tasks**: Commit `cf6657c` previously tried an external `mise-tasks`
  repository, and commit `aaa7827` reverted to project-local tasks only
  (`docs/tooling.md`: "All tasks are local to this repository with no external task
  repository dependency.").
- **Prerequisites**: `git` is already required for repository maintenance. GitHub CLI
  (`gh`) is currently required only for `mise run release` (`docs/tooling.md`).
- **Task validation (`.mise/template/check.py`)**:
  - Every `*.py` file directly inside `.mise/tasks/` must have valid UTF-8 syntax,
    LF line endings, exact first line `#!/usr/bin/env python`, and executable mode on POSIX.
  - Every `*.toml` under `.mise/` and `stacks/` must parse cleanly with `tomllib`.
  - Every `SKILL.md` under `.agents/skills/` and `stacks/` must have frontmatter `name`
    matching its parent directory and a non-empty `description`.
  - `.claude/skills` must remain a symlink to `../.agents/skills`.
- **Task discovery (`mise tasks ls`)**:
  - Executable files in `.mise/tasks/` are discovered automatically without `.py`.
  - Inline tasks in `.mise/config.toml` and `.mise/conf.d/*.toml` appear alongside file
    tasks. Setting `raw = true` (inline) or `#MISE raw_args=true` (file task) forwards
    extra CLI arguments directly to the script.
- **Safety pattern in existing tasks**:
  - Both `.mise/tasks/gcpr.py` and `.mise/tasks/release.py` check
    `git status --porcelain` and abort before making any change if uncommitted edits
    exist.
- **Line endings and symlinks**:
  - `.gitattributes` sets `* text=auto` and `*.py text eol=lf`.
  - `.claude/skills` is a symlink; on native Windows without Developer Mode or
    `core.symlinks=true`, Git materializes symlinks as plain text files.
- **Local configuration override**:
  - `.mise/config.local.toml` is gitignored and lets each machine override `[env]`
    values without modifying tracked files (`docs/tooling.md`).

## 5. Knowns vs Unknowns

### Verified Facts

- Working tree size is ~118 KB across 55 files.
- `dev/` contains both template guides and project-specific working records.
- Three `dev/` README files (`backlog`, `issues`, `principles`) mix template conventions
  with project-editable indexes.
- Stack skills live in `stacks/<stack>/.agents/skills/<name>/` in the template repo,
  but in `.agents/skills/<name>/` in derived projects (where `stacks/` is deleted).
- `git` and Python 3.15.3 (stdlib) are always available in derived projects.

### Unverified Unknowns (Tracked in `open-questions.md`)

- Whether the GitHub template repository is public or private, and whether derived
  projects use SSH, HTTPS, or both.
- Whether `AGENTS.md` or `.mise/tasks/dev.py` should stay out of scope or be updateable.
- Whether restructuring the 3 mixed `dev/` README files is acceptable.
- Whether users prefer a full clean-tree requirement or target-path-only checks.
