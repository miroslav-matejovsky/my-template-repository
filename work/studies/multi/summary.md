# Summary

## Goal

Make this repository a tool that sets up new projects for a chosen stack. Its own files and
the files of new projects no longer mix. A few shared files stay shared.

## The Idea

The root belongs to this repository. `stacks/` belongs to new projects.
`stacks/template.toml` names the root files that belong to both.

| Kind | Where | In a new project |
| --- | --- | --- |
| Tool | Root, not listed | Removed |
| Shared | Root, listed | Kept |
| Stack | `stacks/common` + `stacks/<name>` | Copied in |

## The Two Commands

```text
mise run init phoenix          # once, in a new project
mise run update-template       # any time later
```

## The File You Review

`init` writes `.mise/template.toml` into the project. It names every file that came from the
template, grouped by stack:

- `update`: replaced by `update-template`.
- `keep`: never touched.

Move a line to change the behavior for that project. New template files are added to the list
automatically. A file you already have is never replaced by a new template file.

By default `update` covers `AGENTS.md`, the `work/` guides, tasks, tool versions, skills,
`.golangci.yml`, and `biome.json`. `keep` covers the rest, including principles, license, and
`.go-arch-lint.yml`.

## Main Findings

1. **It works.** Both commands were prototyped in scratch copies, `init` for all four stacks.
2. **`init` is dangerous here.** This repository and a fresh copy look the same. `init` must
   stop when `origin` is the template itself, or when there are uncommitted changes.
3. **Shared files must not link to tool files.** Today they do. New projects would start with
   dead links.
4. **Line endings must be fixed.** Otherwise updates report changes that are not real.
5. **`.env` is ignored only in the Node section.** Splitting `.gitignore` carelessly would
   expose secrets in Go and Elixir projects.
6. **`main` is outdated.** Nothing works for new projects until this branch is merged.

## Status

All [questions](open-questions.md) are answered. The executable plan is in
[`work/plans/project-setup/`](../../plans/project-setup/README.md).
