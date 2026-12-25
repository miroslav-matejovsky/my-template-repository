---
title: "04 - update-template"
dependencies: ["03"]
effort: "M"
complexity: "medium"
---

# 04 - `update-template`

## Objective

`mise run update-template` updates a project exactly as its `.mise/template.toml` says.

## Target Artifacts

- New: `.mise/template/update.py`, `.mise/template/test_update.py`
- Rewritten: `.mise/tasks/update-template.py`
- Changed: `.mise/conf.d/00-shared.toml` (remove `update-work` and `update-skills`)
- Changed: `.mise/template/test_template.py` (remove `UpdateTemplateTaskTest`)
- Changed: `.mise/tasks/README.md`, `.agents/README.md`, `README.md`, `docs/tooling.md`,
  `.mise/template/README.md`, `.todo`

## Implementation Tasks

1. Write `test_update.py` with the cases under Verification.
2. Create `update.py`.
3. Replace `.mise/tasks/update-template.py` with the starter below.
4. Remove the old tests, the two shortcut tasks, and the old options from the documentation.
5. Extend the `stacks/` search in `test_init.py` to `.py` files.
6. Document in `docs/tooling.md`: how `.mise/template.toml` works, the rules table, how to pin
   a tool version in `.mise/config.toml`, and how to restore the lists in
   `work/issues/README.md` and `work/backlog/README.md`.
7. Remove every mention of the template from files that a project uses in daily work, such as
   `AGENTS.md`, skills, and `.agents/README.md`. Add a test for this rule.
8. In `.todo`, replace the entry about `update-template` with the checks from step 05.

## Technical Details

`.mise/tasks/update-template.py` is the starter. It checks that it runs in a project, then
leaves everything else to the clone:

```python
#!/usr/bin/env python
#MISE description="Update files listed under update in .mise/template.toml"
"""Clone the template and run its update script on this project."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main() -> int:
    """Run .mise/template/update.py from a fresh clone and return its exit code."""
    root = Path(os.environ.get("MISE_PROJECT_ROOT", "").strip() or Path.cwd())
    if not (root / ".mise" / "template.toml").is_file():
        print("update-template: .mise/template.toml is missing, run this in a project created with init", file=sys.stderr)
        return 1
    clone = [
        "git", "clone", "--quiet", "--depth", "1", "-c", "core.symlinks=false",
        "--branch", os.environ["TEMPLATE_BRANCH"], os.environ["TEMPLATE_REPO"],
    ]
    with tempfile.TemporaryDirectory(prefix="template-") as folder:
        subprocess.run([*clone, folder], check=True)
        script = Path(folder, ".mise", "template", "update.py")
        return subprocess.run([sys.executable, "-B", str(script), str(root)], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
```

`update.py`. Its path and its single argument, the project folder, are a fixed contract with
all existing projects. State this in the module docstring.

```python
@dataclass(frozen=True)
class Action:
    status: str    # "updated", "added", "kept", "gone"
    section: str
    path: str

def plan_update(template_root: Path, project_root: Path) -> list[Action]: ...
def apply_update(template_root: Path, project_root: Path, actions: Sequence[Action]) -> None: ...
def main(argv: Sequence[str] | None = None) -> int: ...
```

`plan_update` only reads. For each section in the project's file list:

| Situation | Action |
| --- | --- |
| Under `update`, content or mode differs | `updated` |
| Under `update`, content and mode equal | none |
| Under `update`, not listed in the template's section | `gone` |
| Under `keep` | none |
| Default `update` file, not listed in the project, file missing | `added` |
| Default `update` file, not listed in the project, file exists | `kept` |
| Default `keep` file, not listed in the project | none |

`apply_update` writes `updated` and `added` files with their mode. It adds `added` paths to
`update` and `kept` paths to `keep`, and rewrites `.mise/template.toml` only if a path was
added.

Stop before any change with `update-template: <message>` and exit code 1 when:

- `.mise/template.toml` is invalid;
- it has a section that the template does not have;
- `git status --porcelain` prints anything;
- `.gitignore`, `.gitattributes`, or `README.md` is under `update`, because `init` builds them;
- a target is a link or lies outside the project. Take `_ensure_within_root` from the old
  script.

Output: one line per action, then the template commit and "Review with 'git diff'" when files
changed, or "nothing to update".

## Verification

Run `mise run all`. `test_update.py` creates a project with `init_project` and changes a copy
of the template. Cases:

- unchanged template: no action and an empty `git status`;
- one case for each row of the table;
- a line moved from `update` to `keep`: the file stays;
- a second run after an update: no `updated` or `added` action;
- new study in the template's `work/studies/`: not copied;
- change in another stack: not copied;
- an empty `[phoenix]` section in an Elixir project: Phoenix `update` files are added;
- each stop condition: exit code 1 and an unchanged project;
- the starter with `TEMPLATE_REPO` as a `file://` address updates a file;
- the starter without `.mise/template.toml` exits with code 1 before cloning.

## Acceptance Criteria

- `mise run all` passes.
- `git grep -nE "update-work|update-skills|--dry-run|--force" -- . ':!work'` prints nothing.
- `mise run update-template` in the tool repo exits with code 1, names the missing
  `.mise/template.toml`, and changes nothing.

## Non-Goals

- Options for partial updates or a preview.
- Deleting files from projects.
- Merging local changes into updated files.
- Support for projects created before this plan.

## Update Progress

Set step 04 to `Done` in `progress.md`.
