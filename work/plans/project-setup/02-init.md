---
title: "02 - init"
dependencies: ["01"]
effort: "M"
complexity: "medium"
---

# 02 - `init`

## Objective

`mise run init <stack>` turns a fresh copy of the tool repo into a project and writes
`.mise/template.toml`.

## Target Artifacts

- New: `.mise/template/init.py`, `.mise/template/test_init.py`
- Changed: `.mise/template/manifest.py`, `test_manifest.py`, `git_fixture.py`
- Changed: `.mise/conf.d/template.toml` (task `init`)
- Changed: `.agents/README.md`, `.mise/tasks/README.md`, `.mise/config.toml`,
  `stacks/phoenix/.mise/conf.d/phoenix.toml` (remove references to tool files)
- Changed: `AGENTS.md`, `README.md`, `stacks/README.md`, `docs/tooling.md`,
  `.mise/template/README.md`

## Implementation Tasks

1. Add `copy_template(destination)` to `git_fixture.py`. It copies all `list_files` of the tool
   repo, keeps links and file modes, and commits them in a new repository without `origin`.
2. Write `test_init.py` with the cases under Verification. The link test fails at first.
3. Add `resolve_sections` and `format_manifest` to `manifest.py`.
4. Create `init.py` and the mise task.
5. Make the shared files independent of the tool repo:
   - `.agents/README.md`: remove the tables "Active Skills" and "Available Stack Skills", the
     line about updating the table, and the paragraph about `stacks/`.
   - `.mise/tasks/README.md`: remove the links to `docs/tooling.md` and `stacks/README.md`.
     Move these parts of `docs/tooling.md` here: "Setup and configuration", "Core tasks",
     "Releases", "Troubleshooting", and the Windows note about links.
   - `.mise/config.toml`: remove the comments about `outdated-stacks` and `stacks/README.md`.
   - `phoenix.toml`: change the first comment to "Phoenix tasks. Loaded after elixir.toml and
     replaces its setup task."
6. Add to "Skills" in `AGENTS.md`: "This file is shared by all projects created from the
   template. Put project rules in `.agents/skills/project/SKILL.md`, not here."
7. Replace the manual copy steps in `README.md` and `stacks/README.md` with `init`.

## Technical Details

Task in `.mise/conf.d/template.toml`:

```toml
[tasks.init]
description = "Turn a fresh copy of this repository into a project: mise run init <stack>"
raw = true
run = "python -B .mise/template/init.py"
```

`manifest.py`:

```python
def resolve_sections(manifest: dict[str, Section], stacks: Sequence[str]) -> list[str]: ...
def format_manifest(sections: Mapping[str, Section]) -> str: ...
```

- `resolve_sections` returns `shared`, `common` if present, then each stack after its
  `requires`, without repeats. It raises `ManifestError` for no stack, an unknown stack, and
  for `shared` or `common` given as a stack. The message lists the available stacks.
- `format_manifest` returns TOML with sorted paths, one per line, without `requires`. It
  starts with this header:

```toml
# Files this project got from the template.
# update: replaced by `mise run update-template`.
# keep:   never touched. Move a line here to stop its updates.
# Comments you add are lost when update-template adds a new file to the list.
```

`init.py`:

```python
@dataclass(frozen=True)
class ProjectFile:
    content: bytes
    mode: int

def repository_id(url: str) -> str: ...
def check_preconditions(root: Path, template_repo: str) -> None: ...
def collect_files(root: Path, manifest: dict[str, Section], sections: Sequence[str]) -> dict[str, ProjectFile]: ...
def init_project(root: Path, stacks: Sequence[str], template_repo: str) -> list[str]: ...
def main(argv: Sequence[str] | None = None) -> int: ...
```

Order inside `init_project`. Everything up to 4 only reads:

1. Load the file list and resolve the sections.
2. `check_preconditions`: stop when `origin` and `template_repo` have the same
   `repository_id`, and when `git status --porcelain` prints anything. A repository without
   `origin` is allowed.
3. `collect_files`: read all files of all sections except `shared`. Stop when two sections
   provide the same path.
4. Format the project's file list.
5. Delete files from `git ls-files -z` that are not in `[shared]`. Remove folders that become
   empty. Shared files are not rewritten.
6. Delete `.mise/template/__pycache__/` and the empty `.mise/template/`.
7. Write the collected files with their modes, then `.mise/template.toml`. Use LF.

`repository_id` returns `github.com/owner/name` for all of these:

- `git@github.com:owner/name.git`
- `ssh://git@github.com/owner/name.git`
- `https://github.com/owner/name`
- `https://user@github.com/owner/name.git/`

`main` reads `TEMPLATE_REPO` from the environment and stops when it is empty. Expected errors
print `init: <message>` and exit with code 1. On success it prints the stacks, the number of
files, and these next steps: review `.mise/template.toml`, adjust `docs/principles/`, create
the application, run `mise run all`, commit.

## Verification

Run `mise run all`. `test_init.py` covers, for every stack in `stacks/template.toml`:

- every relative Markdown link points to an existing file;
- no `.md` or `.toml` file contains `stacks/` or `outdated-stacks`;
- the files in the project are exactly those in `.mise/template.toml`, plus that file;
- all TOML and JSON files parse, `.vscode/settings.json` with `check.parse_jsonc`;
- all `.mise/tasks/*.py` are executable (not on Windows);
- `.claude/skills` is a link to `../.agents/skills`;
- `.mise/template/` does not exist.

And once:

- `phoenix` gives the sections `shared`, `elixir`, `phoenix` in this order;
- an ignored file such as `.mise/config.local.toml` survives;
- `init` stops and changes no file for: `origin` as SSH, `origin` as HTTPS, an uncommitted
  change, no stack, unknown stack `rust`, and `go elixir`.

## Acceptance Criteria

- `mise run all` passes.
- `mise run init go` in the tool repo prints that `origin` is the template and exits with
  code 1. `git status` is unchanged.
- `README.md` and `stacks/README.md` contain no `cp -a` or `rm -rf` command.

## Non-Goals

- Starters for `README.md`, `.todo`, and `docs/README.md`. A project has none until step 03.
- Joining `.gitignore` and `.gitattributes`.
- Committing, installing tools, or creating application code.

## Update Progress

Set step 02 to `Done` in `progress.md`.
