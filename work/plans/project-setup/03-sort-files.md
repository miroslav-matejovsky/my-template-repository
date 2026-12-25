---
title: "03 - Sort the files"
dependencies: ["02"]
effort: "M"
complexity: "medium"
---

# 03 - Sort the Files

## Objective

Every file is a shared, stack, or tool file at its final place. Projects get starters and
ignore rules for their stack only. All files use LF.

## Target Artifacts

- New: `stacks/common/` with 8 files
- New: `.gitignore` in `go`, `elixir`, `phoenix`, `astro`
- New: `.gitattributes` in `go`, `elixir`, `astro`
- New: `.mise/conf.d/00-shared.toml`
- Renamed: `stacks/<stack>/.claude/settings.<stack>.json` to `settings.json`
- Moved: `.mise/tasks/doctor.py`, `.mise/config.local.toml.example` to `stacks/common/`
- Removed: `.mise/conf.d/template.toml`
- Changed: `.gitignore`, `.gitattributes`, `.mise/config.toml`, `stacks/template.toml`
- Changed: `.mise/template/init.py`, `check.py`, `test_init.py`, `test_template.py`
- Changed: `docs/tooling.md`, `docs/README.md`, `stacks/README.md`, `.mise/tasks/README.md`

## Implementation Tasks

1. Extend `test_init.py` with the cases under Verification.
2. In `init.py`, join `.gitignore` and `.gitattributes` from all sections in order, with one
   empty line between parts. Any other path provided twice stays an error.
3. In `init.py`, replace `{{project}}` in the root `README.md` with the folder name.
4. Create `stacks/common/` and the stack parts with the content below.
5. Rename the Claude settings files.
6. Split `.mise/config.toml` into `00-shared.toml` and the tool's own tasks. Move the tasks
   from `template.toml` into `.mise/config.toml`, then delete `template.toml`.
7. Replace the root `.gitignore` and `.gitattributes` with the tool versions below.
8. Convert the working copy to LF:

   ```sh
   git ls-files --eol | awk '$2 == "w/crlf"' | cut -f2 | xargs -d '\n' sed -i 's/\r$//'
   ```

   `git status` may list these files until the next `git add`. `git diff` shows no change for
   them.
9. Update `stacks/template.toml` as shown below.
10. In `check.py`, allow `README.md` in `stacks/common` and keep the rule for other stacks.
    Add a check that no tracked file has CRLF.
11. Update the documentation: `docs/tooling.md` covers only the tool repo, `stacks/README.md`
    explains the layout and how to add a stack.

## Technical Details

`stacks/common/`:

| File | Content |
| --- | --- |
| `README.md` | `# {{project}}`, one line for the purpose, "Getting started" with `mise trust` and `mise run all` |
| `.todo` | The heading and the four rule lines of the root `.todo`, no items |
| `docs/README.md` | `# Documentation` and a link to `principles/README.md` |
| `.mise/config.toml` | Comment only: project tools, variables, and tasks go here and win over `.mise/conf.d/` |
| `.mise/config.local.toml.example` | Moved, unchanged |
| `.mise/tasks/doctor.py` | Moved, unchanged |

`stacks/common/.gitignore`:

```gitignore
# mise and task scripts
.mise/config.local.toml
__pycache__/
*.pyc
bin/
.test-results/
.cache/
.data/
.tmp/
.repos/

# Secrets
.env
.env.*
!.env.example
```

Stack parts of `.gitignore`, taken from today's root file:

| Stack | Rules |
| --- | --- |
| `go` | `.gocache/` |
| `elixir` | `_build/`, `deps/`, `/cover/`, `erl_crash.dump`, `*.ez`, `*.plt`, `*.plt.hash` |
| `phoenix` | `/priv/static/assets/`, `/priv/static/cache_manifest.json` |
| `astro` | `node_modules/`, `dist/`, `.astro/` |

`stacks/common/.gitattributes`:

```gitattributes
# LF in the repository and in every checkout, regardless of core.autocrlf.
* text=auto eol=lf

# Keep Markdown out of the GitHub language statistics.
*.md linguist-documentation

# Never convert or diff.
*.exe binary
*.gif binary
*.gz binary
*.jpeg binary
*.jpg binary
*.png binary
*.svg binary
*.tar binary
*.zip binary
```

Stack parts of `.gitattributes`:

| Stack | Rules |
| --- | --- |
| `go` | `vendor/** linguist-vendored`; `linguist-generated` for `*_generated.go`, `*_gen.go`, `*.pb.go`, `*.mock.go` |
| `elixir` | `*.ex diff=elixir`, `*.exs diff=elixir` |
| `astro` | `linguist-generated` for `*.min.js`, `*.bundle.js`, `*.chunk.js` |

Each stack part starts with a comment line naming the stack.

Root `.gitignore`: `.mise/config.local.toml`, `__pycache__/`, `*.pyc`, `.test-results/`,
`.cache/`, `.tmp/`. Root `.gitattributes`: `* text=auto eol=lf`.

`.mise/conf.d/00-shared.toml`:

```toml
# Shared by all projects created from the template. Replaced by `mise run update-template`.
# Put project settings in .mise/config.toml, which wins over every file in .mise/conf.d/.

[tools]
# Runs the task scripts in .mise/tasks/.
python = "3.15.3"

[env]
# Source of `mise run update-template`. Override in .mise/config.local.toml, for example to
# use SSH or a fork.
TEMPLATE_REPO = "https://github.com/miroslav-matejovsky/template-repository.git"
TEMPLATE_BRANCH = "main"

[tasks.default]
description = "Show available tasks"
run = "mise tasks ls"
```

`update-work` and `update-skills` also move here. Step 04 removes them. The `00-` prefix loads
this file first, so stacks can override it.

Root `.mise/config.toml`: `init`, `template-check`, `outdated-stacks`, and `all`, unchanged.

Changes in `stacks/template.toml`:

- `[shared]` `update`: `.mise/conf.d/00-shared.toml` replaces `.mise/config.toml`.
- `[shared]` `keep`: remove `.claude/settings.json`, `.gitattributes`, `.gitignore`,
  `.mise/config.local.toml.example`, `.mise/tasks/doctor.py`.
- New section after `[shared]`:

  ```toml
  # Files from stacks/common that every project gets.
  [common]
  update = []
  keep = [
    ".gitattributes",
    ".gitignore",
    ".mise/config.local.toml.example",
    ".mise/config.toml",
    ".mise/tasks/doctor.py",
    ".todo",
    "README.md",
    "docs/README.md",
  ]
  ```

- `[go]`, `[elixir]`, `[astro]` `keep`: `.claude/settings.json` replaces
  `.claude/settings.<stack>.json`. Add `.gitattributes` and `.gitignore`.
- `[phoenix]` `keep`: add `.gitignore`.

## Verification

Run `mise run all`. New cases in `test_init.py`, for every stack:

- `git check-ignore .env` succeeds and `git check-ignore .env.example` fails;
- `README.md` starts with the folder name and contains no `{{`;
- `.gitattributes` contains `* text=auto eol=lf`;
- `.todo` contains no list item;
- `docs/tooling.md` does not exist.

And once:

- `phoenix`: `.gitignore` contains the parts of `common`, `elixir`, and `phoenix` in this
  order;
- `go`: `.gitignore` contains neither `node_modules/` nor `_build/`;
- `go elixir` is still refused.

`test_template.py`: a file with CRLF is reported, `stacks/common/README.md` is accepted, and
`stacks/go/README.md` is rejected.

## Acceptance Criteria

- `mise run all` passes.
- `git ls-files --eol | grep -c w/crlf` prints `0`.
- `mise tasks ls` in the tool repo lists `init`, `template-check`, `outdated-stacks`, and `all`.
- `.mise/conf.d/` in the tool repo contains only `00-shared.toml`.

## Non-Goals

- Changing tool versions, linter rules, or skills.
- Splitting `.vscode/settings.json`.

## Update Progress

Set step 03 to `Done` in `progress.md`.
