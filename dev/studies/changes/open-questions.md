# Open Questions

Review and answer these questions before writing an implementation plan.
Each question states the facts from this repository, why the choice matters, and a
recommended default.

## 1. Where should `principles/` live?

**Question**: Should `principles/` move to `docs/principles/`, root `principles/`, or
root `.principles/`?

**Context**:
- `AGENTS.md` defines `docs/` for enduring architecture and design documentation.
- Existing root dot-folders (`.agents/`, `.claude/`, `.github/`, `.mise/`, `.vscode/`)
  are tool or platform directories; core human-authored docs (`AGENTS.md`, `README.md`,
  `docs/`) have no dot prefix.
- In VS Code and GitHub, `.principles/` sorts to the top of the tree next to `.agents/`
  and `.todo`.
- In POSIX CLI and search tools (`ls`, `rg`, `fd`, shell globs), `.principles/` is hidden
  or skipped by default unless `-a` or `--hidden` is passed.

**Why it matters**:
This sets the permanent path referenced by `AGENTS.md`, `plans/README.md`, `docs/`, and
every derived project, and determines whether principles are discoverable by default CLI
tools or pinned at the top of IDE trees.

**Recommendation**:
Move to `docs/principles/`. It keeps principles visible in all tools, groups enduring
design truths under `docs/`, and avoids adding another root directory. Choose root
`principles/` if you want top-level standalone prominence without CLI hiding, or
`.principles/` only if VS Code/GitHub top-pinning matters more to you than CLI search
visibility.

## 2. What should replace `dev/`, and should it have a dot prefix?

**Question**: Should `dev/` be renamed to `work/`, `.work/`, `workbench/`, or `wip/`?

**Context**:
- Remaining contents are `backlog/`, `issues/`, `plans/`, and `studies/` (all transient
  working records deleted once finished).
- `dev/README.md` already calls them "Working records used to understand and evolve this
  repository."
- `tasks/` collides with `.mise/tasks/`; `workspace/` collides with Go/pnpm/VS Code
  workspaces; `planning/` creates `planning/plans/`.
- `.todo` is already a dot-prefixed transient working file at the repository root.
- If dot-prefixed (`.work/`), `rg` and `fd` skip draft studies and plans during normal
  code searches, but searching inside `.work/` requires passing `.work` or `--hidden`.

**Why it matters**:
The name appears in file paths, `README.md`, `.todo`, and `mise` tasks (`mise run <name>`,
`mise run update-<name>`).

**Recommendation**:
Use `work/` (no dot prefix) for maximum discoverability and simple CLI search. If you
want a dot prefix specifically to separate transient working records from enduring docs
and source code, use `.work/` paired with `docs/principles/` (or `principles/`) rather
than dot-prefixing principles.

## 3. Should `mise run <work>` still list `principles`?

**Question**: Once `principles/` moves outside the working-records folder, should the
overview task (`.mise/tasks/work.py`) scan only `plans`, `studies`, `issues`, and
`backlog`, or also print `principles` from its new location?

**Context**:
- `.mise/tasks/dev.py` currently scans `plans`, `studies`, `issues`, `backlog`, and
  `principles`.
- `dev.py` has specialized status logic for the four working categories (step counts,
  `open-questions.md`, severity, value), but none for `principles`.
- Principles change rarely and are already indexed in `principles/README.md`.

**Why it matters**:
Keeps task scope aligned with directory boundaries and avoids coupling the work overview
script to two separate directories.

**Recommendation**:
Scan only the four working-record categories (`plans`, `studies`, `issues`, `backlog`)
and remove `principles` from the overview script.

## 4. Should old `dev` / `update-dev` task names be removed cleanly?

**Question**: Should we replace `dev` and `update-dev` directly with the new names
(for example `work` and `update-work`) without keeping backwards-compatibility aliases?

**Context**:
- `AGENTS.md` and `dev/principles/experimentation.md` state that backward compatibility
  is not maintained during the experimentation phase.
- Existing derived projects running their old `update-dev` task against updated `main`
  will not crash; `.mise/tasks/update-template.py` returns `(no matching files to
  update)` when `dev/` is absent in the template repo.

**Why it matters**:
Keeping legacy aliases or dual-path scanning adds dead weight to `.mise/config.toml`,
`update-template.py`, and tests.

**Recommendation**:
Rename cleanly in one cut with no aliases and no fallback to `dev/`.

## 5. Should the four subfolder names stay unchanged?

**Question**: Keep `backlog/`, `issues/`, `plans/`, and `studies/` as they are?

**Context**:
- All four names are already plain, distinct, and accurately describe their contents.
- Their README formats and `.mise/tasks/dev.py` category logic are built around them.

**Why it matters**:
Confirms whether scope is limited to separating `principles/` and renaming the parent
folder.

**Recommendation**:
Keep `backlog/`, `issues/`, `plans/`, and `studies/` unchanged.

## 6. Does the ASCII-only rule still apply to `principles/` after the split?

**Question**: Should `principles/` keep the ASCII-only text/diagram rule, or follow
standard `docs/` Markdown conventions?

**Context**:
- `dev/README.md` enforces ASCII-only text and diagrams because `dev/` is working
  records, not user-facing or technical documentation.
- `dev/principles/evidence.md` line 6 already contains a Unicode arrow, while
  `AGENTS.md` requests plain ASCII punctuation in output.

**Why it matters**:
Determines whether `principles/README.md` should explicitly state an ASCII rule once it
leaves `dev/README.md`'s scope.

**Recommendation**:
Keep plain ASCII in principle text (consistent with `AGENTS.md`), and remove the
working-record "ASCII diagrams only" disclaimer from principles if they move under
`docs/principles/`.

## 7. Should `.vscode/settings.json` folder icons be updated?

**Question**: Should `vsicons.associations.folders` in `.vscode/settings.json` be
updated from `"dev"` to the new folder name (and should the stale `"mise-tasks"` entry
also be cleaned up)?

**Context**:
- `.vscode/settings.json` lines 82-95 map `"dev"` -> `"docs"` icon and `"mise-tasks"` ->
  `"config"` icon (`mise-tasks` was removed in commit `aaa7827`).

**Why it matters**:
Keeps editor configuration synchronized with actual repository folders (Boy Scout Rule).

**Recommendation**:
Update `"dev"` to the chosen working-records folder name (or remove if default icon is
fine) and remove the stale `"mise-tasks"` entry.
