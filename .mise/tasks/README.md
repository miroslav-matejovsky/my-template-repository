# Tasks

Shared tasks of this repository. Run them as `mise run <name>`. `mise tasks ls` lists all
tasks, including those of the project's stack.

## Tasks in This Folder

| Task | Behavior |
| --- | --- |
| `clean` | Removes `.test-results`, `.cache`, `site`, `bin`, and project `.exe` files. Keeps dependency and build folders. Does not follow directory links or junctions. |
| `doctor` | Placeholder for the project's own environment checks. Not part of `all`. |
| `gcpr` | Git close pull request. After the pull request of `mirmat-wip` was merged and its remote branch deleted: switches to `main`, pulls, recreates `mirmat-wip` from `main`, and pushes it. Stops without changes if a precondition fails. |
| `release` | Validates, tags, pushes, and publishes a semantic version as a GitHub release. |
| `update-template` | Replaces the files listed under `update` in `.mise/template.toml`. |
| `work` | Shows an overview of `work/`. `--detailed` lists items per category. Categories with more items than `--limit` (default `5`, `0` disables it) are summarized. |

Stacks add their own tasks here, such as `test`.

## Setup

1. Install [mise](https://mise.jdx.dev/getting-started.html) and Git. Releases also need an
   authenticated GitHub CLI (`gh`).
2. Review the files in `.mise/`, then run `mise trust`.
3. Run `mise run all`. mise installs missing tools automatically.

If a project needs more than tools, such as dependencies or a database, it defines a `setup`
task.

## Configuration

| File | Content |
| --- | --- |
| `.mise/config.toml` | Tools, variables, and tasks of the project itself |
| `.mise/conf.d/*.toml` | Settings for the task scripts, and the tools and tasks of the stack |
| `.mise/config.local.toml` | Private settings of one machine, ignored by Git. Copy `.mise/config.local.toml.example` to start. |

Entries in `.mise/config.toml` win over `.mise/conf.d/`, and `.mise/config.local.toml` wins
over both. A task in a TOML file wins over a script of the same name in this folder.

Prefer tools from mise over system packages. Programs missing from the mise registry are
often available as `conda:<name>`.

## Writing a Task Script

- Start with `#!/usr/bin/env python` and describe the task in a `#MISE` comment.
- Use only Python's standard library. Scripts run on Windows, Linux, and macOS.
- Use LF line endings and make the script executable in Git:
  `git add --chmod=+x -- .mise/tasks/<name>.py`.

## Releases

```text
mise run release 0.1.0
mise run release 0.2.0-rc.1
```

Requires `main`, a clean working tree, and a local HEAD equal to `origin/main`. The tag must
not exist yet. The task creates an annotated tag, pushes it, and creates a GitHub release with
generated notes. Prerelease versions are marked as prereleases. If publishing fails after the
push, the error names the pushed tag and the command to retry.

## Troubleshooting

- mise reports untrusted configuration: review the named file and run `mise trust`.
- Run a tool with the project's version outside a task: `mise exec -- <command>`.
- A test run failed: read the log at the path that `mise run test` prints.
