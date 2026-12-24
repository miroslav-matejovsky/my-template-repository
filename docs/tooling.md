# Development tooling

`.mise/config.toml` declares the shared task-script Python runtime and default task.
Active project or template overlays live in `.mise/conf.d/*.toml`. Executable Python
file tasks live in `.mise/tasks` and are discovered automatically by mise. Python task
scripts use only the standard library and work on Windows, Linux, and macOS.

Language and framework packs live inactive under `stacks/` so maintaining this template
repository does not install every language's toolchain. Derived projects copy one stack
(plus an optional framework overlay such as `phoenix` on `elixir`) and delete `stacks/`,
`.mise/conf.d/template.toml`, and `.mise/template/`.

## Setup and configuration

Install [mise](https://mise.jdx.dev/getting-started.html), review `.mise/config.toml`
and `.mise/conf.d/`, and run `mise trust` followed by `mise run all`. `mise run`
installs missing tools automatically, so a separate `mise install` step is not required.
Git must be available for repository maintenance. GitHub CLI (`gh`) must be installed
and authenticated for releases.

Avoid requiring system packages for project tools. Programs missing from the mise
registry are often available via `conda:<name>` without sudo. If a Go project needs cgo,
`zig` in `[tools]` with `CC = "zig cc"` in `[env]` can replace a system C compiler
(not yet verified in this template).

When a project needs setup beyond tool installation (such as dependencies, a database,
or generated code), define a `setup` task so humans and agents can run `mise run setup`.

All tasks are local to this repository with no external task repository dependency.
Python file tasks live in `.mise/tasks` with `#!/usr/bin/env python` shebangs, LF line
endings, and executable permissions in Git (`git add --chmod=+x -- .mise/tasks/<name>.py`).
Inline tasks are defined as `[tasks.<name>]` in `.mise/config.toml` or `.mise/conf.d/*.toml`.

Tool versions are explicit in `[tools]`. To change a tool version in a derived project,
edit its entry in `.mise/conf.d/<stack>.toml`; the next `mise run` installs the updated
version (or run `mise install` explicitly). In the template repository itself, use
`mise run outdated-stacks` (or `mise run outdated-stacks --bump`) to check or update
versions across all stacks in `stacks/`.

For private environment variables, copy `.mise/config.local.toml.example` to
`.mise/config.local.toml`, replace the example values, and run `mise trust` if prompted.
mise applies its `[env]` values to tasks and `mise exec` commands. Local mise
configuration files are ignored by Git.

## Core tasks

Run tasks as `mise run <name>`. `mise run` or `mise tasks ls` lists available tasks.

| Task | Behavior |
| --- | --- |
| `default` | Lists available tasks (`mise tasks ls`). |
| `clean` | Removes `.test-results`, `.cache`, `site`, `bin`, and project `.exe` files. Preserves `.git`, `.venv`, `vendor`, `node_modules`, `_build`, `deps`, `target`, and `.astro` while scanning executables. Does not follow directory links or junctions. |
| `doctor` | Project-local template placeholder in `.mise/tasks/doctor.py`; prints a notice that no checks are performed yet. Extend with project-specific checks. Not part of `all`. |
| `dev` | Shows an overview of `dev/` (`plans`, `studies`, `issues`, `backlog`, `principles`). Defaults to a summarized view (`-s`/`--summary`); pass `-d`/`--detailed` to list items per category. Categories exceeding `--limit` (default `5`; `0` disables the limit) fall back to a summarized view. |
| `gcpr` | Git close pull request. On `mirmat-wip` with a clean tree and no `mirmat-wip` branch on origin: switches to `main`, pulls, deletes and recreates `mirmat-wip` from `main`, and pushes it with upstream tracking. Stops without changes if any precondition fails. Pull requests are managed manually. |
| `release` | Validates, tags, pushes, and publishes a semantic version GitHub release. |
| `update-template` | Replaces local `dev/` READMEs (excluding `dev/principles/`) and locally existing template skills from the template repository's `main` branch. Supports `all` (default), `dev`, or `skills`, plus `--dry-run`, `--force`, `--repo`, and `--branch`. |
| `update-dev` | Shortcut for `update-template dev`; replaces `dev/README.md` and `dev/<folder>/README.md` except `dev/principles/`. |
| `update-skills` | Shortcut for `update-template skills`; replaces locally existing `.agents/skills/<name>/` directories matching template skills without installing new ones. |

## Template maintenance tasks

Defined in `.mise/conf.d/template.toml` and backed by `.mise/template/`. Remove both
when creating a project from this template.

| Task | Behavior |
| --- | --- |
| `all` | Runs `clean` and `template-check`. |
| `template-check` | Validates Python syntax, TOML/JSON/JSONC configs, skill frontmatter, task shebangs/LF/executable bits, `.claude/skills` symlink, and unit tests in `.mise/template/`. |
| `outdated-stacks` | Runs `mise outdated` in isolation for every stack under `stacks/` that declares `[tools]`. Pass `--bump` to bump versions. |

## Stacks

See [`stacks/README.md`](../stacks/README.md) for activation and cleanup steps. Each
language stack defines `all`, `fmt`, `lint`, `test`, and `deps` (plus stack-specific
tasks), and writes timestamped UTF-8 test logs to `.test-results/unit-<timestamp>.log`:

- **`go`** (`stacks/go/`): `tidy`, `fmt`, `vet`, `deadcode`, `arch-lint`, `lint`, `test` (`gotestsum`), `run`, `vendor`, `deps`, `all`. Includes `.golangci.yml` and `.go-arch-lint.yml`.
- **`elixir`** (`stacks/elixir/`): `setup` (`mix deps.get`), `fmt` (`mix format`), `compile` (`mix compile --warnings-as-errors`), `lint` (`mix credo --strict`), `test` (`mix test`), `deps` (`mix hex.outdated`), `all`.
- **`phoenix`** (`stacks/phoenix/`): Framework overlay for `elixir`; sets `setup` to `mix setup` and adds `run` (`mix phx.server`) and `db-reset` (`mix ecto.reset`).
- **`astro`** (`stacks/astro/`): `setup` (`pnpm install`), `fmt` (`biome format`), `lint` (`biome check`), `check` (`astro check`), `test` (`vitest run`), `build` (`astro build`), `run` (`astro dev`), `deps` (`pnpm outdated`), `all`. Includes `biome.json`.

## Editor and agent configuration

- `.gitattributes` and `.gitignore` remain multi-language with labeled sections.
- `.vscode/settings.json` stays a single shared file at root; adjust per project as needed.
- `.claude/settings.json` stays generic (`ENABLE_LSP_TOOL=1`). Each language stack
  provides `.claude/settings.<language>.json` with its LSP plugin configuration; copy it
  over `.claude/settings.json` when activating that language.

## Template updates

Derived projects can pull the latest `dev/` conventions and template skills from the
template repository's `main` branch without versioning:

```text
mise run update-template
mise run update-dev --dry-run
mise run update-skills
```

- `TEMPLATE_REPO` and `TEMPLATE_BRANCH` defaults are configured under `[env]` in
  `.mise/config.toml`. Override them per machine in `.mise/config.local.toml` (for
  example to switch HTTPS/SSH or point to a fork) or per run with `--repo` and `--branch`.
- `update-dev` replaces `dev/README.md` and `dev/<folder>/README.md` for every subfolder
  under `dev/` except `dev/principles/`, which stays out of sync. Project plans, studies,
  issues, and backlog items are untouched. Dynamic tables in `dev/backlog/README.md` and
  `dev/issues/README.md` are overwritten directly; restore project-specific entries via
  `git diff`.
- `update-skills` replaces only locally existing `.agents/skills/<name>/` directories
  that match a skill in the template repository (root `.agents/skills/` or
  `stacks/*/.agents/skills/`). It never auto-installs new skills and leaves
  project-specific skills untouched.
- Tasks refuse to run inside the template repository itself and require clean Git state
  in target paths unless `--force` is passed.

## Releases

```text
mise run release 0.1.0
mise run release 0.2.0-rc.1
```

The script accepts semantic versions with an optional leading `v`. It requires `main`,
a clean working tree, authenticated GitHub CLI, and a local HEAD matching `origin/main`
after fetching. The version tag must be absent locally and on origin.

After validation, the script creates an annotated tag, pushes it to origin, and creates
a GitHub release with generated notes. Prerelease versions are marked as prereleases. If
publishing fails after the push, the error identifies the pushed tag and the GitHub
command to retry after checking for an existing release.

## Agent skills

Active project skills live in `.agents/skills/` (see [`.agents/README.md`](../.agents/README.md)).
Template stack skills live in `stacks/<name>/.agents/skills/<name>/SKILL.md` until copied
into a derived project. Claude Code reads `.claude/skills/`, which is committed as a
relative symlink to `../.agents/skills`.

On native Windows (outside WSL), enable Windows Developer Mode and set
`git config --global core.symlinks true` before cloning or checking out so Git
materializes the symlink instead of a plain text file.

## Troubleshooting

If mise reports untrusted configuration, review the file it names and run `mise trust`.
`mise run` installs missing tools automatically; run `mise install` if you want to
pre-install them explicitly. Use `mise exec -- <command>` to run a tool with the
project's versions without activating mise in your shell. For failed tests, inspect the
log path printed by `mise run test`.
