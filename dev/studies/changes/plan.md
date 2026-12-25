# High-Level Plan: Split Principles and Rename dev/

High-level guide from resolving open questions to applying the rename cleanly.
Detailed executable steps belong in a plan folder once the open questions are answered.

## Phase 1: Resolve Open Questions

Review [open-questions.md](open-questions.md) and confirm:

1. Target path for `principles/` (`docs/principles/`, `principles/`, or `.principles/`).
2. New name and dot-prefix choice for `dev/` (`work/`, `.work/`, `workbench/`, or `wip/`).
3. Whether the overview task drops `principles` or keeps listing them.
4. Clean cut with no legacy `dev` / `update-dev` aliases.
5. Keeping `backlog/`, `issues/`, `plans/`, and `studies/` unchanged.
6. Documentation rule for `principles/` (ASCII vs standard `docs/`).
7. `.vscode/settings.json` icon cleanup.

## Phase 2: Create Implementation Plan

Create a short executable plan covering the exact file moves, script updates, test
updates, and doc updates, evaluated against the repository principles.

## Phase 3: Move Folders and Update Tooling (TDD)

1. Update unit tests in `.mise/template/test_template.py` first to expect the new
   working-records folder, renamed task module, removed `EXCLUDED_DEV_DIRS` logic, and
   separate principles path staying untouched by template updates.
2. Move `dev/principles/` to its chosen destination and rename `dev/` to the chosen
   working-records folder.
3. Update internal paths in the moved README files (`README.md`, `backlog/README.md`,
   `plans/README.md`, `studies/README.md`).
4. Rename and update `.mise/tasks/dev.py` (preserving `#!/usr/bin/env python`, LF line
   endings, and executable bit).
5. Update `.mise/tasks/update-template.py` (remove `EXCLUDED_DEV_DIRS`, rename target
   and functions) and `.mise/config.toml` (rename `update-dev` task).
6. Run `mise run all` and the renamed overview task to verify everything passes.

## Phase 4: Update Documentation and Editor Config

1. Update `AGENTS.md` with the new principles path.
2. Update `README.md` (including fixing the existing `dev/study` typo), `docs/README.md`
   (if principles move under `docs/`), `docs/tooling.md`, `.mise/tasks/README.md`,
   `.mise/template/README.md`, and `.todo`.
3. Update `.vscode/settings.json` folder icon associations.
4. Remove this study (`changes/`) once implementation is complete, and keep a note in
   `.todo` to verify `mise run update-template` in a real derived project.
