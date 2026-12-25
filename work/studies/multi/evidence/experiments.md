# Experiments

Run on 2026-12-25 with mise 2026.12.15, Python 3.15.3, and Git 2.43.0 on Linux (WSL). All
changes were made in temporary clones, which are not kept. This repository and the existing
projects were only read.

## 1. Today's manual setup

Followed the README for `go`: copy the stack, remove `stacks`, `template.toml`, and
`.mise/template`.

- 9 dead links in 4 files: `.agents/README.md` (5), `README.md` (2), `.mise/tasks/README.md`
  (1), `docs/tooling.md` (1).
- 8 files still mention stacks or the template.
- `README.md`, `LICENSE`, `.todo`, and `docs/` of the tool repo remain.

## 2. Which mise file wins

Defined the same tasks, variables, and tools in several files.

| Conflict | Winner |
| --- | --- |
| `.mise/config.toml` and `.mise/conf.d/*.toml` | `config.toml`, for tasks, variables, and tools |
| `conf.d/elixir.toml` and `conf.d/phoenix.toml` | `phoenix.toml`, last by name |
| `conf.d/00-shared.toml` and `conf.d/elixir.toml` | `elixir.toml` |
| Task in a TOML file and script in `.mise/tasks/` | TOML file |

The `00-` prefix therefore lets stacks override shared settings, and projects override both.
Files added later to `conf.d/` in an already trusted folder were accepted without a new
prompt.

## 3. Line endings

- Git setting on this machine: `core.autocrlf=true`. The root `.gitattributes` sets
  `* text=auto` without `eol`.
- 27 of 57 files in the working copy have CRLF. All are LF inside Git.
- `update-template` on a project with `eol=lf`: 6 paths reported as updated, 6 files listed by
  `git status`, 0 lines in `git diff`.
- After setting `* text=auto eol=lf` in the template: 0 changed files.

## 4. Prototype of `init`

First version, before the decisions. Experiment 7 repeats it with the final design.

A 46-line script in a clone reshaped to the proposed layout.

| Stack | Files before | Files after |
| --- | ---: | ---: |
| `go` | 69 | 32 |
| `elixir` | 69 | 29 |
| `phoenix` | 69 | 31 |
| `astro` | 69 | 30 |

- The script removed itself and its task while running, without errors.
- The `.claude/skills` link stayed intact and `mise tasks ls` listed the right tasks.
- Each result had 8 dead links, all from shared files: `.agents/README.md` (5),
  `.mise/tasks/README.md` (2), `work/README.md` (1).
- It refused to run with `origin` set to the template, with uncommitted changes, with the
  unknown stack `rust`, and with `go elixir` (both provide `.claude/settings.json`). All checks
  run before the first change.
- The prototype compared only the repository name in `origin`. The real check should compare
  with `TEMPLATE_REPO`.
- Stack-level `.gitignore` files hid 0 stack files in the tool repo.
- The current `template-check` rejects `stacks/common/README.md`.

## 5. Prototype of `update`

First version, before the decisions.

A 9-line script in the project and an 18-line script in the template, on a Phoenix project
with its own changes.

- Nothing new in the template: 21 template-owned files compared, 0 changed.
- After template changes: `AGENTS.md`, `phoenix.toml`, `update.py`, and a new
  `work/ideas/README.md` arrived.
- Not copied: a study in the template's `work/studies/`, a change in the `go` stack, a change
  in the `common` `doctor.py`.
- Untouched in the project: `.mise/config.toml`, `doctor.py`, `.gitignore`, an own plan, an own
  skill.
- The project's own `all` task and Erlang version stayed in effect.

Update from `main` as it is now (`5e1f128`): nothing to update. `main` has no `work/` and no
`stacks/`.

## 6. Existing projects

Five personal projects, compared with the template while ignoring line endings. They are not
named because this repository is public.

| Project | `AGENTS.md`: lines only in project | Lines only in template | Notes |
| --- | ---: | ---: | --- |
| A | 2 | 1 | Has a project skill |
| B | 6 | 11 | Older template wording, one line reworded |
| C | 6 | 10 | Older template wording only |
| D | 186 | 45 | Many framework and platform rules |
| E | 16 | 85 | Short file of its own |

- None uses the current layout. All still have `dev/`, and two load tasks from the former
  separate tasks repository.
- All three projects with a mise configuration define their own tools and tasks, so a
  project-owned `.mise/config.toml` is needed.
- Three set `* text=auto eol=lf`.
- One has a license file (MIT).
- Two have their own `doctor.py`.

## 7. Prototype with the TOML file

`stacks/template.toml` listed every file by name, 56 entries in 6 sections. `init` and
`update-template` used only this list. Together with the list handling they took 60 dense
lines.

`init` for each stack:

- `go` 39 files, `elixir` 36, `phoenix` 38, `astro` 37, including `.mise/template.toml`.
- 7 dead links each, all in `.agents/README.md` and `.mise/tasks/README.md`. The link in
  `work/README.md` works, because principles are now copied.
- mise did not load `.mise/template.toml`.
- **Problem found**: Python left `.mise/template/__pycache__/` behind. Git ignores it, so
  deleting tracked files does not remove it.

`update-template` on a Go project:

| Case | Result |
| --- | --- |
| Template unchanged | 0 changed files |
| `.golangci.yml` moved to `keep`, changed in the template | Project version stayed |
| `.go-arch-lint.yml` and a principle changed on both sides | Project versions stayed |
| `AGENTS.md` and `go.toml` changed in the template | Replaced |
| New `work/ideas/README.md` in the template | Added and listed under `update` |
| New template task `audit.py`, project already had its own | Project version stayed, listed under `keep` |
| Template task `deadcode.py` removed | File stayed, reported on every run |
| New principle and new study in the template | Not copied |
| Second run | 0 changed files |
| Uncommitted changes | Refused |

Adding an empty `[phoenix]` section to an Elixir project and running `update-template` added
the Phoenix skill and tasks.
