---
title: "01 - File list"
dependencies: []
effort: "S"
complexity: "low"
---

# 01 - File List

## Objective

`stacks/template.toml` states for every file of a new project whether updates replace it.
`mise run template-check` fails when the list is wrong.

## Target Artifacts

- New: `stacks/template.toml`
- New: `.mise/template/manifest.py`, `.mise/template/test_manifest.py`
- New: `.mise/template/git_fixture.py`
- Changed: `.mise/template/check.py`, `.mise/template/test_template.py`
- Changed: `.mise/template/README.md`, `docs/tooling.md`

## Implementation Tasks

1. Create `git_fixture.py` with `init_repo(path)`. Move the Git setup from
   `UpdateTemplateTaskTest._git` and `_init_git_repo` in `test_template.py` into it. Use it
   there.
2. Write `test_manifest.py` with the cases under Verification.
3. Create `manifest.py` with the functions below.
4. Create `stacks/template.toml` with the content below. It describes today's layout. Step 03
   changes it.
5. Call `check_manifest` from `validate_repo` in `check.py`.
6. Extend `ValidateRepoTest._build_valid_repo` in `test_template.py`: add a matching
   `stacks/template.toml` and call `init_repo`.
7. Describe the file list in `docs/tooling.md` and the new modules in
   `.mise/template/README.md`.

## Technical Details

Format:

- One section per source: `[shared]` for root files, any other name for `stacks/<name>/`.
- `update` and `keep`: required lists of file paths as they appear in a project.
- `requires`: optional list of stacks that must come first. Only used by `phoenix`.

`manifest.py`:

```python
SHARED = "shared"
COMMON = "common"

@dataclass(frozen=True)
class Section:
    update: tuple[str, ...]
    keep: tuple[str, ...]
    requires: tuple[str, ...] = ()

class ManifestError(ValueError): ...

def load_manifest(path: Path) -> dict[str, Section]: ...
def source_path(template_root: Path, section: str, relative: str) -> Path: ...
def list_files(root: Path) -> list[str]: ...
def check_manifest(root: Path) -> list[str]: ...
```

- `load_manifest` raises `ManifestError` for unknown keys, a missing list, a value that is not
  a string, an absolute path, a path with `..` or a backslash, and a path listed twice in one
  section. Messages name the file, section, and path.
- `source_path` returns `template_root / relative` for `shared`, otherwise
  `template_root / "stacks" / section / relative`.
- `list_files` returns existing files from
  `git ls-files -z --cached --others --exclude-standard`. Files ignored by Git are left out,
  because they would not reach a clone.
- `check_manifest` returns one message for each problem:
  - a folder in `stacks/` without a section, or a section without a folder;
  - a file in `stacks/<section>/` that is not listed;
  - a listed file that does not exist or is ignored by Git;
  - a name in `requires` without a section.

`stacks/template.toml`:

```toml
# What a new project gets, and what `mise run update-template` replaces later.
# update: replaced by update-template.
# keep:   copied once by init, then owned by the project.
# These are the defaults. Each project has its own copy in .mise/template.toml.

# Files in the root of this repository that are also part of every project.
# Root files that are not listed here are removed by init.
[shared]
update = [
  ".agents/README.md",
  ".github/copilot-instructions.md",
  ".mise/config.toml",
  ".mise/tasks/README.md",
  ".mise/tasks/clean.py",
  ".mise/tasks/gcpr.py",
  ".mise/tasks/release.py",
  ".mise/tasks/update-template.py",
  ".mise/tasks/work.py",
  "AGENTS.md",
  "CLAUDE.md",
  "work/README.md",
  "work/backlog/README.md",
  "work/issues/README.md",
  "work/plans/README.md",
  "work/studies/README.md",
]
keep = [
  ".claude/settings.json",
  ".claude/skills",
  ".gitattributes",
  ".gitignore",
  ".mise/config.local.toml.example",
  ".mise/tasks/doctor.py",
  ".vscode/settings.json",
  "LICENSE",
  "docs/principles/README.md",
  "docs/principles/configuration.md",
  "docs/principles/evidence.md",
  "docs/principles/experimentation.md",
]

[go]
update = [
  ".agents/skills/go/SKILL.md",
  ".golangci.yml",
  ".mise/conf.d/go.toml",
  ".mise/tasks/deadcode.py",
  ".mise/tasks/test.py",
]
keep = [
  ".claude/settings.go.json",
  ".go-arch-lint.yml",
]

[elixir]
update = [
  ".agents/skills/elixir/SKILL.md",
  ".mise/conf.d/elixir.toml",
  ".mise/tasks/test.py",
]
keep = [
  ".claude/settings.elixir.json",
]

[phoenix]
requires = ["elixir"]
update = [
  ".agents/skills/phoenix/SKILL.md",
  ".mise/conf.d/phoenix.toml",
]
keep = []

[astro]
update = [
  ".agents/skills/astro/SKILL.md",
  ".mise/conf.d/astro.toml",
  ".mise/tasks/test.py",
  "biome.json",
]
keep = [
  ".claude/settings.astro.json",
]
```

## Verification

Run `mise run all`. `test_manifest.py` covers:

- the real `stacks/template.toml` loads and `check_manifest` returns no message;
- each invalid input of `load_manifest` raises `ManifestError`;
- each problem of `check_manifest` gives a message with the path;
- a listed file that `.gitignore` hides is reported.

## Acceptance Criteria

- `mise run all` passes.
- Removing any line from `[go]` makes `mise run template-check` exit with code 1 and print the
  file path.
- Adding an unlisted file to `stacks/astro/` does the same.

## Non-Goals

- Moving or renaming files.
- Reading the list in a project.

## Update Progress

Set step 01 to `Done` in `progress.md`.
