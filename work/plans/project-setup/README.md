# Plan: Project Setup Tool

Turn this repository into a tool that sets up new projects for a chosen stack and updates
them later. Background and evidence: [`work/studies/multi/`](../../studies/multi/README.md).

- [alternatives.md](alternatives.md): other approaches and why they were not chosen.
- [assessment.md](assessment.md): feasibility, risks, validation, rollback.
- [progress.md](progress.md): current status.

## Words

| Word | Meaning |
| --- | --- |
| **tool repo** | This repository. |
| **project** | A repository created from the tool repo. |
| **file list** | `stacks/template.toml` here, `.mise/template.toml` in a project. |

## Goal

```text
mise run init phoenix          # once, in a fresh copy of the tool repo
mise run update-template       # any time later
```

- `init` leaves only shared files and the files of the chosen stack.
- `update-template` replaces only files that the project's `.mise/template.toml` lists under
  `update`.

## Scope

Included: the file list, `init`, the split into shared, stack, and tool files, the new
`update-template`, checks, tests, and documentation.

Excluded: generating application code, combining two language stacks, moving existing
projects to the new layout, updating principles in existing projects.

## Architecture Impact

```text
tool repo                                       project
─────────────────────────────                   ─────────────────────────────
root files listed in [shared]  ──── init ────>  same paths
stacks/common/                 ──── init ────>  root
stacks/<stack>/                ──── init ────>  root
stacks/template.toml           ──── init ────>  .mise/template.toml (matching sections)

.mise/template/update.py       <── clone ─────  .mise/tasks/update-template.py
        └───────── replaces files listed under `update` ────────>
```

- `stacks/template.toml` is the only place that classifies files.
- `.mise/conf.d/` belongs to the template. `.mise/config.toml` belongs to the project and
  wins.
- The tool repo follows the same rule: its own tasks are in `.mise/config.toml`.

## Steps

| Step | Result | Depends on |
| --- | --- | --- |
| [01](01-file-list.md) | File list exists and is checked | - |
| [02](02-init.md) | `mise run init <stack>` works | 01 |
| [03](03-sort-files.md) | Files are sorted into shared, stack, and tool | 02 |
| [04](04-update-template.md) | `mise run update-template` follows the project's file list | 03 |
| [05](05-live-check.md) | Verified in a real project (manual) | 04 |

**Do not merge to `main` between steps.** New projects are created from `main`, and steps 02
and 03 leave projects incomplete until step 04 is done.

## Deliverables

- `stacks/template.toml`, `stacks/common/`
- `.mise/template/manifest.py`, `init.py`, `update.py`, `git_fixture.py`, and their tests
- `.mise/conf.d/00-shared.toml`
- New `.mise/tasks/update-template.py`
- Updated `README.md`, `docs/`, `stacks/README.md`, `.agents/README.md`,
  `.mise/tasks/README.md`, `.mise/template/README.md`, `AGENTS.md`, `.todo`

## Success Criteria

1. For each of `go`, `elixir`, `phoenix`, and `astro`, a test builds a project that has no dead
   Markdown link, no tool file, and a complete `.mise/template.toml`.
2. `update-template` against an unchanged template changes 0 files.
3. A file moved to `keep` in `.mise/template.toml` is not changed by `update-template`.
4. `init` changes nothing when `origin` is the template or when changes are uncommitted.
5. `template-check` fails when a stack file is missing from `stacks/template.toml`.
6. `mise run all` passes.

## Check Against `docs/principles`

- **Experimentation**: old tasks and the old layout are removed without a transition.
- **Configuration is documentation**: what an update changes is readable in one file.
- **Evidence before assumption**: both commands were prototyped. Untested parts are in step 05.
