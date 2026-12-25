# Repository Inventory: dev/ and principles/

Point-in-time factual baseline at commit `6e70038` (2026-12-24, `update template`).

## 1. Current Root Directory Layout

Observed via `ls -la` and `.gitignore`:

| Entry | Kind | Visibility | Lifespan | Ownership / Purpose |
| --- | --- | --- | --- | --- |
| `.agents/` | dir | dot-prefixed | enduring | Agent skills and skill guide |
| `.claude/` | dir | dot-prefixed | enduring | Claude Code config and symlink to `../.agents/skills` |
| `.git/` | dir | dot-prefixed | tool-managed | Git internals |
| `.gitattributes` | file | dot-prefixed | enduring | Git line ending and Linguist rules |
| `.gitignore` | file | dot-prefixed | enduring | Git ignore rules |
| `.github/` | dir | dot-prefixed | enduring | GitHub config (`copilot-instructions.md`) |
| `.mise/` | dir | dot-prefixed | enduring | mise config, task scripts, template checks |
| `.todo` | file | dot-prefixed | transient | Short-lived external/live verification actions |
| `.vscode/` | dir | dot-prefixed | enduring | VS Code editor settings |
| `AGENTS.md` | file | visible | enduring | Shared core rules for agents and contributors |
| `CLAUDE.md` | file | visible | enduring | Pointer (`@AGENTS.md`) |
| `LICENSE` | file | visible | enduring | Project license |
| `README.md` | file | visible | enduring | User-facing intro and `dev/` workflow overview |
| `dev/` | dir | visible | mixed | Working records plus enduring `principles/` |
| `docs/` | dir | visible | enduring | Technical documentation (`README.md`, `tooling.md`) |
| `stacks/` | dir | visible | template-only | Inactive language/framework packs (deleted in derived repos) |

Gitignored dot-directories in `.gitignore`: `.test-results/`, `.cache/`, `.data/`,
`.tmp/`, `.repos/`, `.gocache/`, `.astro/`.

Pattern observed:

- Every existing dot-prefixed directory at root (`.agents`, `.claude`, `.git`,
  `.github`, `.mise`, `.vscode`) is tool, editor, or platform configuration.
- `.todo` is the only human/agent working artifact at root with a dot prefix, and it is
  short-lived/transient.
- Core human-authored governance and enduring documentation (`AGENTS.md`, `README.md`,
  `docs/`) have no dot prefix.

## 2. Current `dev/` Contents and Lifecycle Comparison

Observed across `dev/README.md`, `dev/*/README.md`, `.mise/tasks/dev.py`, and
`.mise/tasks/update-template.py`:

| Subfolder | Purpose | Lifespan | Project-Owned vs Template-Synced | Special Logic in `dev.py` |
| --- | --- | --- | --- | --- |
| `dev/principles/` | Governing truths considered before every decision | Enduring (outlives tech/code) | Project-owned; explicitly excluded from `update-dev` | None (name + H1 only) |
| `dev/studies/` | Point-in-time evidence-backed examinations | Transient (deleted after acting; see commit `6e70038`) | README synced by `update-dev`; study folders project-owned | Checks `open-questions.md` |
| `dev/plans/` | Active step-by-step implementation specs | Transient (deleted when complete) | README synced by `update-dev`; plan folders project-owned | Counts `NN-*.md` step files |
| `dev/issues/` | Confirmed defects awaiting a fix | Transient (deleted when fixed) | README synced by `update-dev`; issue files project-owned | Groups/formats `severity`, `status`, `kind`, `complexity` |
| `dev/backlog/` | Unplanned implementation and tuning work | Transient (deleted when picked up or dropped) | README synced by `update-dev`; item files project-owned | Groups/formats `value`, `effort`, `complexity` |

Additional factual observations inside `dev/`:

- `dev/README.md` states: "Working records used to understand and evolve this
  repository. This is not user-facing or technical documentation, therefore only ASCII
  diagrams and text are allowed."
- `dev/principles/evidence.md` line 6 currently contains a Unicode arrow
  (`Observe -> Hypothesize` written with U+2192), while `dev/principles/README.md` does
  not mention an ASCII-only rule.
- `dev/studies/README.md` uses Unicode box-drawing characters in its example tree.
- `dev/issues/README.md` uses a relative link `../backlog/README.md` (folder-name
  independent).
- `dev/principles/README.md` uses only relative links (`configuration.md`, `evidence.md`,
  `experimentation.md`).

## 3. Complete Reference Inventory (Blast Radius)

Every repository file referencing `dev/`, `principles`, `update-dev`, or `dev.py`:

### A. Inside `dev/`

- `dev/README.md`: title `# Dev`, category table (`principles/README.md` row), flow text.
- `dev/backlog/README.md` (line 6): mentions `dev/backlog/`.
- `dev/plans/README.md` (line 45): mentions `dev/principles`.
- `dev/studies/README.md` (line 11): mentions `dev/studies/`.

### B. Tooling and Task Scripts (`.mise/`)

- `.mise/config.toml` (lines 23-26): `[tasks.update-dev]` description (`Replace dev/
  READMEs (excluding principles) from template main`) and command
  `python .mise/tasks/update-template.py dev`.
- `.mise/tasks/dev.py`:
  - `#MISE description` and module docstring.
  - `CATEGORIES = ("plans", "studies", "issues", "backlog", "principles")`.
  - `scan_dev()` hardcodes `root / "dev"` and error `dev directory not found`.
  - `format_overview()` hardcodes `dev overview (summary)` and `dev overview (detailed)`.
  - Line 142 skips dot-prefixed entries inside category folders (`entry.name.startswith(".")`).
- `.mise/tasks/update-template.py`:
  - `#MISE description` and module docstring referencing `dev/` and `excluding principles`.
  - `EXCLUDED_DEV_DIRS = frozenset({"principles"})` (line 26).
  - `TARGETS = ("all", "dev", "skills")` (line 27).
  - `collect_dev_files()` scans `template_root / "dev"`, skips `EXCLUDED_DEV_DIRS` and
    dot-prefixed directories (line 133).
  - `sync_dev()` copies `dev/README.md` and `dev/<folder>/README.md`.
  - `update_template()` checks `git status --porcelain -- dev` (line 248).
  - If `template_root / "dev"` does not exist, `collect_dev_files()` returns `[]`
    without raising an error (lines 125-126).
- `.mise/tasks/README.md` (lines 6, 10-12): documents `dev.py`, `update-template.py`,
  and `update-dev`.
- `.mise/template/README.md` (line 12): lists `dev` in `test_template.py` summary.
- `.mise/template/test_template.py`:
  - `import dev` (line 21).
  - `DevTaskTest` (lines 236-248): tests scanning `dev/principles/p1.md`.
  - `UpdateTemplateTaskTest` (lines 250-541): creates `dev/` + `dev/principles/`
    fixtures and verifies `dev/principles/` is excluded from `update-dev`.

### C. Root and Technical Documentation

- `AGENTS.md` (line 17): `Bigger decisions must be evaluated against principles defined
  in dev/principles folder.`
- `README.md` (lines 46-47, 54-74): references `mise run dev`, `dev/` folder,
  `update-dev`, section `How to use the dev folder for agentic development`, and
  existing typo `dev/study` (line 60).
- `docs/tooling.md` (lines 54, 57-58, 93-112): documents `dev`, `update-template`,
  `update-dev`, and `excluding dev/principles/`.
- `docs/README.md` (lines 1-4): technical doc index (would gain an entry if principles
  move under `docs/principles/`).
- `.todo` (lines 5-6, 10): mentions `dev/plans/`, `dev/backlog/`, `dev/backlog/README.md`,
  and `update-dev`.

### D. Editor Configuration

- `.vscode/settings.json` (lines 82-95): `vsicons.associations.folders` maps `"dev"` to
  icon `"docs"` and `"mise-tasks"` (leftover from commit `cf6657c`) to icon `"config"`.
  `files.exclude` is not set.

### E. Stacks and Other Tasks

- `stacks/`: zero references to `dev/` or `principles/`.
- All four stacks (`go`, `elixir`, `phoenix`, `astro`) define `[tasks.run]` for running
  the app or dev server; none define a `dev` task.
- `.mise/tasks/` already uses the word `tasks` for `mise` runnable scripts.

## 4. Observed Tool Behavior Relevant to Dot-Prefixes

- **POSIX shells**: `ls` without `-a` hides dot-prefixed entries; shell globs (`*`,
  `*/README.md`) do not match dot-prefixed entries.
- **CLI search tools (`rg`, `fd`)**: skip dot-prefixed directories by default unless
  `--hidden` is passed or the dot-prefixed path is given explicitly.
- **This repository's Python scripts**: `.mise/tasks/dev.py` (line 142) and
  `.mise/tasks/update-template.py` (lines 133, 155, 210) skip entries whose name starts
  with `.` when scanning a parent directory. (Directly opening a known path like
  `root / ".work"` still works.)
- **VS Code Explorer and GitHub web UI**: tracked dot-prefixed folders are not hidden
  (since `.vscode/settings.json` has no `files.exclude`). Instead, they sort at the top
  of the directory tree ahead of non-dot folders.

## 5. Facts vs Unknowns

### Verified Facts

- `principles/` has the opposite lifecycle and ownership model from `backlog/`,
  `issues/`, `plans/`, and `studies/`.
- Keeping `principles/` inside `dev/` already forced an exclusion rule
  (`EXCLUDED_DEV_DIRS`) into `update-template.py` and repeated caveats across 5 files.
- `README.md` explicitly states the workflow and principles apply to both humans and
  agents, not only AI agents.
- No stack in `stacks/` references `dev/` or `principles/`.
- Renaming `dev/` in the template repo will cause older derived repos running their
  existing `update-dev` script to print `(no matching files to update)` rather than
  crashing.

### Unknowns (Tracked in `open-questions.md`)

- Whether IDE/GitHub top-pinning matters more to the maintainer than CLI/search
  visibility (`ls`, `rg`, `fd`).
- Whether principles should live inside `docs/principles/` or as a top-level folder
  (`principles/` or `.principles/`).
- Preferred replacement name for `dev/` (`work`, `.work`, `workbench`, `wip`, or other).
- Whether the overview task (`mise run <name>`) should drop `principles` or still list
  them separately.
