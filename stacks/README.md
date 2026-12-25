# Stacks

Files for new projects, one folder per stack. They are inactive here, so that maintaining this
repository does not install every language's toolchain. `mise run init <stack>` copies them into
the root of a new project.

A project uses one language stack. `phoenix` builds on `elixir` and includes it.

## Available Stacks

Every stack provides its tools and tasks in `.mise/conf.d/<stack>.toml` and a skill in
`.agents/skills/<stack>/`. Language stacks define at least `fmt`, `lint`, `test`, `deps`, and
`all`. Their `test` task writes a log to `.test-results/`.

| Stack | Further tasks | Further files |
| --- | --- | --- |
| `go` | `tidy`, `vet`, `deadcode`, `arch-lint`, `run`, `vendor` | `.golangci.yml`, `.go-arch-lint.yml`, Claude Code settings |
| `elixir` | `setup`, `compile` | Claude Code settings |
| `phoenix` | `setup` (replaces the one from `elixir`), `run`, `db-reset` | |
| `astro` | `setup`, `check`, `build`, `run` | `biome.json`, Claude Code settings |

[`template.toml`](template.toml) lists all files and says which of them later updates replace.

## Common Files

`common/` is part of every project: starters for `README.md`, `.todo`, and `docs/README.md`, an
empty `.mise/config.toml`, the `doctor` task, and the general part of `.gitignore` and
`.gitattributes`. `init` appends the stack's part to these two files.

## Adding or Changing a Stack

1. Put the files into `stacks/<name>/` at the path they have in a project. `.gitignore` and
   `.gitattributes` contain only what the stack adds to `common/`.
2. List each file in `template.toml` under `update` or `keep`. If the stack builds on another
   one, name it under `requires`.
3. Run `mise run all`. The tests build a project for every stack and check the result.

## Tool Versions

Check or raise the pinned versions of all stacks:

```sh
mise run outdated-stacks
mise run outdated-stacks --bump
```
