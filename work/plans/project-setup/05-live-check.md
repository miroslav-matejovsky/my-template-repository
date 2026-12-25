---
title: "05 - Live check"
dependencies: ["04"]
effort: "S"
complexity: "low"
---

# 05 - Live Check (Manual)

## Objective

Setup and update work with GitHub, Windows, and real stack tools. Done by you, not by an
agent.

## Target Artifacts

- `main` on GitHub
- One temporary project
- `.todo`, `work/plans/project-setup/`, `work/studies/multi/` (cleanup)

## Implementation Tasks

1. Merge `mirmat-wip` to `main`.
2. In the GitHub settings of this repository, enable "Template repository".
3. Create a temporary project with "Use this template" and clone it.
4. Run `mise trust` and `mise run init phoenix`. Read `.mise/template.toml`. Commit.
5. Create the application and run `mise run all`.
6. Move one line from `update` to `keep`, commit, and run `mise run update-template`.
7. Repeat steps 3, 4, and 6 on Windows with `core.symlinks` enabled.
8. Repeat steps 3 to 5 with `astro`.
9. Delete the temporary projects, this plan, and the study. Remove finished lines from `.todo`.

## Technical Details

Not covered by automated tests:

- GitHub keeps the `.claude/skills` link and executable scripts when it copies a template.
- On Windows, `init` can delete its own folder, `update-template` can replace itself, and the
  temporary clone is removed.
- `mise run all` works with real Elixir, Phoenix, and Astro applications.
- Generators such as `mix phx.new` and `pnpm create astro` may want to replace `README.md` or
  `.gitignore`. Keep the versions from `init` and add what is missing.

## Verification

- After task 4: `ls -l .claude/skills` shows a link, `git ls-files -s .mise/tasks` shows mode
  `100755`, and `.mise/template/` does not exist.
- After task 6: `git status --short` is empty when `main` has not changed since task 3.

## Acceptance Criteria

- All checks above pass on Linux.
- The setup and update checks pass on Windows.
- `mise run all` passes in one Phoenix and one Astro project.
- Each failure is recorded as a file in `work/issues/`.

## Non-Goals

- Moving existing projects to the new layout.

## Update Progress

Set step 05 to `Done` in `progress.md`, then remove the plan.
