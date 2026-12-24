# Development tooling

`.mise/config.toml` declares tool versions, remote task includes from
[mise-tasks](https://github.com/miroslav-matejovsky/mise-tasks) (`tasks/common` and
`tasks/go`, pinned to a semver tag), and project-local file tasks in `.mise/tasks`.
mise installs Go, Python, golangci-lint, and the Go command-line tools. Shared and
local Python task scripts use only the standard library and work on Windows, Linux,
and macOS.

## Setup and configuration

Install [mise](https://mise.jdx.dev/getting-started.html), review `.mise/config.toml`, and run
`mise trust` followed by `mise run all`. `mise run` installs missing tools automatically,
so a separate `mise install` step is not required. Git must be available for repository
maintenance and fetching remote task includes. GitHub CLI (`gh`) must be installed
and authenticated for releases.

Avoid requiring system packages for project tools. Programs missing from the mise
registry are often available via `conda:<name>` without sudo. If a project needs cgo,
`zig` in `[tools]` with `CC = "zig cc"` in `[env]` can replace a system C compiler
(not yet verified with Go in this template).

When a project needs setup beyond tool installation (such as a database or generated
code), add a `setup` task in `.mise/tasks` so humans and agents can run `mise run setup`.

Remote `git::` task includes require `[settings] experimental = true` in
`.mise/config.toml`. Shared task packs are pinned to a semver tag (such as
`?ref=v0.1.1`) so mise's remote git cache stays predictable. To update shared tasks,
bump the `?ref=` tag in `.mise/config.toml`. Project-local executable scripts live
in `.mise/tasks`, which is listed last in `task_config.includes` so local tasks can
also override shared ones. You can also override a shared task with an inline
`[tasks.<name>]` in `.mise/config.toml`.

Tool versions are explicit in `[tools]`. Keep the Go version aligned with `go.mod`.
Go command-line packages use mise's [go backend](https://mise.jdx.dev/dev-tools/backends/go.html).
golangci-lint uses its published binary. To change a tool version, edit its entry
in `.mise/config.toml`; the next `mise run` installs the updated version (or run
`mise install` explicitly).

For private environment variables, copy `.mise/config.local.toml.example` to
`.mise/config.local.toml`, replace the example values, and run `mise trust` if prompted.
mise applies its `[env]` values to tasks and `mise exec` commands. Local mise
configuration files are ignored by Git.

## Tasks

Run tasks as `mise run <name>`. `mise run` or `mise tasks ls` lists available tasks.
Shared tasks come from `mise-tasks` (`tasks/common` and `tasks/go`); project-local
tasks live in `.mise/tasks`.

| Task | Behavior |
| --- | --- |
| `all` | Runs clean, tidy, fmt, vet, deadcode, arch-lint, lint, and test in order; stops on failure. |
| `clean` | Removes `.test-results`, `.cache`, `site`, `bin`, and project `.exe` files. Preserves `.git`, `.venv`, and `vendor` while scanning executables. Does not follow directory links or junctions. |
| `tidy` | Runs `go mod tidy`. |
| `fmt` | Formats Go packages with `go fmt ./...`. |
| `vet` | Runs `go vet ./...`. |
| `deadcode` | Checks `./cmd/...`; fails on findings or tool errors. |
| `arch-lint` | Checks package dependencies using `.go-arch-lint.yml`. |
| `lint` | Runs golangci-lint using `.golangci.yml`. |
| `test` | Runs Go unit tests with gotestsum. |
| `run` | Starts the example application with `go run ./cmd/...`. |
| `vendor` | Runs `go mod tidy` and `go mod vendor`. |
| `deps` | Tidies modules and lists direct dependencies with available updates. |
| `release` | Validates, tags, pushes, and publishes a Go module release. |
| `doctor` | Project-local template placeholder in `.mise/tasks/doctor.py`; prints a notice that no checks are performed yet. Extend with project-specific checks. Not part of `all`. |
| `dev` | Shows an overview of `dev/` (`plans`, `studies`, `issues`, `backlog`, `principles`). Defaults to a summarized view (`-s`/`--summary`); pass `-d`/`--detailed` to list items per category. Categories exceeding `--limit` (default `5`; `0` disables the limit) fall back to a summarized view. |
| `gcpr` | Git close pull request. On `mirmat-wip` with a clean tree and no `mirmat-wip` branch on origin: switches to `main`, pulls, deletes and recreates `mirmat-wip` from `main`, and pushes it with upstream tracking. Stops without changes if any precondition fails. Pull requests are managed manually. |

`test` streams combined Go test output to the terminal and writes a UTF-8 log to
`.test-results/unit-<timestamp>.log`. The task fails when tests fail. `all` removes
previous logs during cleanup.

## Dependencies

Run `mise run deps` to inspect module updates. After editing dependency versions,
run `mise run vendor` to synchronize module metadata and the vendor tree, then
review the resulting changes. Check case-only dependency path collisions when
moving a vendor tree between Windows and Linux.

## Releases

```text
mise run release 0.1.0
mise run release 0.2.0-rc.1
```

The script accepts semantic versions with an optional leading `v`. It requires
`main`, a clean working tree, authenticated GitHub CLI, and a local HEAD matching
`origin/main` after fetching. The version tag must be absent locally and on origin.

After validation, the script creates an annotated tag, pushes it to origin, and
creates a GitHub release with generated notes. Prerelease versions are marked as
prereleases. If publishing fails after the push, the error identifies the pushed
tag and the GitHub command to retry after checking for an existing release.

## Agent skills

Language and project skills live in `.agents/skills/` (see [`.agents/README.md`](../.agents/README.md)).
Claude Code reads `.claude/skills/`, which is committed as a relative symlink to
`../.agents/skills`.

On native Windows (outside WSL), enable Windows Developer Mode and set
`git config --global core.symlinks true` before cloning or checking out so Git
materializes the symlink instead of a plain text file.

## Troubleshooting

If mise reports untrusted configuration, review the file it names and run
`mise trust`. `mise run` installs missing tools automatically; run `mise install`
if you want to pre-install them explicitly. Use `mise exec -- <command>`
to run a tool with the project's versions without activating mise in your shell.
For failed Go tests, inspect the log path printed by `mise run test`.
