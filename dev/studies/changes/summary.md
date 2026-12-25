# Summary: Splitting Principles and Renaming dev/

## Goal

Separate enduring `principles/` from transient working records (`backlog/`, `issues/`,
`plans/`, `studies/`), evaluate dot-prefixing `principles/`, and replace `dev/` with a
clearer name.

## Key Findings

1. **`principles/` and the other four folders have opposite lifecycles.**
   `principles/` is permanent, normative, and project-owned. `backlog/`, `issues/`,
   `plans/`, and `studies/` are temporary working records deleted after completion whose
   README guides sync from the template repository. Mixing them already forced
   `EXCLUDED_DEV_DIRS = frozenset({"principles"})` into `.mise/tasks/update-template.py`
   and awkward `(excluding principles)` caveats across five files.
2. **`dev/` is a misleading name.**
   It suggests dev scripts or dev servers (including `mise run dev`), required a custom
   folder icon override in `.vscode/settings.json`, and does not describe working records.
3. **Dot-prefixing `.principles/` has an inverted visibility trade-off.**
   In VS Code and GitHub, tracked dot-folders pin to the top of the tree near `.agents/`
   and `.todo`. However, `ls`, `rg`, `fd`, and shell globs skip dot-folders by default,
   and every existing dot-folder in this repo is tool config while enduring docs
   (`AGENTS.md`, `README.md`, `docs/`) have no dot prefix.
4. **If a dot prefix is used, it fits transient working records better than principles.**
   `.todo` is already a dot-prefixed transient working file at root. Pairing
   `docs/principles/` (visible, enduring) with `.work/` (dot-prefixed, transient) aligns
   with `.todo` and keeps draft studies/plans out of default code searches.
5. **`work/` is the clearest replacement for `dev/`.**
   It matches `dev/README.md` ("Working records"), covers all four subfolders naturally,
   has no collision across Go, Elixir, Phoenix, Astro, or `.mise/tasks/`, and reads
   cleanly as `mise run work` and `mise run update-work`.

## Recommended Structure

Primary recommendation (**Layout A**: no new dot-folders, clean root):

```text
docs/
+-- README.md
+-- principles/          # enduring, project-owned (never touched by update-work)
+-- tooling.md

work/                    # transient working records (READMEs synced by update-work)
+-- README.md
+-- backlog/
+-- issues/
+-- plans/
+-- studies/
```

Tasks: `mise run work` (replaces `dev`) and `mise run update-work` (replaces
`update-dev`, with `EXCLUDED_DEV_DIRS` removed).

Main alternatives if you want visual dot-separation:

- **Layout B (`docs/principles/` + `.work/`)**: dot-prefixes transient work next to
  `.todo` while keeping enduring principles visible in CLI and search tools.
- **Layout C (`.principles/` + `work/`)**: your initial idea; pins principles to the top
  of VS Code/GitHub trees, accepting default CLI/ripgrep hiding.
- **Layout D (`principles/` + `work/`)**: both visible at root without dot prefixes.

## Decisions Needed Before Implementing

See [open-questions.md](open-questions.md) for context and recommendations on:

1. Principles location and dot-prefix (`docs/principles/` vs `principles/` vs `.principles/`).
2. Replacement name and dot-prefix for `dev/` (`work/` vs `.work/` vs `workbench/` vs `wip/`).
3. Whether the overview task (`mise run work`) should omit `principles` or still list them.
4. Dropping `dev` / `update-dev` cleanly with no compatibility aliases.
5. Keeping the four subfolder names (`backlog`, `issues`, `plans`, `studies`) unchanged.
6. Clarifying whether `principles` keeps or drops the ASCII-only rule.
7. Updating `.vscode/settings.json` folder icons (and removing stale `mise-tasks`).
