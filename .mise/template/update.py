"""Update a project from this repository: python update.py <project folder>.

Fixed contract: every project runs .mise/template/update.py from a fresh clone with the
project folder as the only argument. Moving this file or changing the argument breaks
`mise run update-template` in all existing projects.

The project's .mise/template.toml decides what is replaced. Everything is checked before the
first change.
"""

from dataclasses import dataclass, replace
from pathlib import Path
import stat
import sys
from typing import Optional, Sequence

from manifest import (
    DEFAULTS_PATH,
    PROJECT_PATH,
    ManifestError,
    format_manifest,
    load_manifest,
    source_path,
)
from repository import RepositoryError, require_clean, run_git, write_file

TEMPLATE_ROOT = Path(__file__).resolve().parents[2]

UPDATED = "updated"
ADDED = "added"
KEPT = "kept"
GONE = "gone"
NOTES = {
    KEPT: f" (your own file, now listed under keep in {PROJECT_PATH})",
    GONE: f" (no longer in the template, remove its line from {PROJECT_PATH})",
}


@dataclass(frozen=True)
class Action:
    """What an update does with one file.

    updated: replaced. added: new in the template, copied. kept: new in the template, but the
    project has its own file. gone: listed in the project, but no longer part of the template.
    """

    status: str
    section: str
    path: str


def _check_target(project_root: Path, path: str) -> None:
    """Refuse to write through links or outside the project."""
    target = project_root / path
    if target.is_symlink() or target.is_junction():
        raise RepositoryError(f"{path} is a link; list it under keep in {PROJECT_PATH}")
    if not target.resolve().is_relative_to(project_root.resolve()):
        raise RepositoryError(f"{path} is outside the project")


def _differs(source: Path, target: Path) -> bool:
    if not target.exists() or source.read_bytes() != target.read_bytes():
        return True
    if sys.platform == "win32":
        return False
    return bool((source.stat().st_mode ^ target.stat().st_mode) & stat.S_IXUSR)


def plan_update(template_root: Path, project_root: Path) -> list[Action]:
    """Compare a project with the template and return the actions. Changes nothing."""
    defaults = load_manifest(template_root / DEFAULTS_PATH)
    listed = load_manifest(project_root / PROJECT_PATH)
    actions: list[Action] = []
    for name, section in listed.items():
        if name not in defaults:
            raise ManifestError(f"{PROJECT_PATH}: section [{name}] is not in the template")
        for path in section.update:
            if path not in defaults[name].files:
                actions.append(Action(GONE, name, path))
                continue
            _check_target(project_root, path)
            if _differs(source_path(template_root, name, path), project_root / path):
                actions.append(Action(UPDATED, name, path))
        for path in defaults[name].update:
            if path in section.files:
                continue
            _check_target(project_root, path)
            status = KEPT if (project_root / path).exists() else ADDED
            actions.append(Action(status, name, path))
    return actions


def apply_update(template_root: Path, project_root: Path, actions: Sequence[Action]) -> None:
    """Write the files and add new ones to the project's file list."""
    listed = load_manifest(project_root / PROJECT_PATH)
    for action in actions:
        section = listed[action.section]
        if action.status in (UPDATED, ADDED):
            source = source_path(template_root, action.section, action.path)
            write_file(project_root / action.path, source.read_bytes(), source.stat().st_mode)
        if action.status == ADDED:
            listed[action.section] = replace(section, update=(*section.update, action.path))
        elif action.status == KEPT:
            listed[action.section] = replace(section, keep=(*section.keep, action.path))
    if any(action.status in (ADDED, KEPT) for action in actions):
        write_file(project_root / PROJECT_PATH, format_manifest(listed).encode("utf-8"), 0o644)


def main(argv: Optional[Sequence[str]] = None, template_root: Path = TEMPLATE_ROOT) -> int:
    """Update the project given as the only argument."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) != 1:
        print("update-template: expected the project folder as the only argument", file=sys.stderr)
        return 1
    project_root = Path(arguments[0])
    try:
        actions = plan_update(template_root, project_root)
        require_clean(project_root)
        commit = run_git(template_root, "rev-parse", "--short", "HEAD").strip()
        apply_update(template_root, project_root, actions)
    except (ManifestError, RepositoryError, OSError) as error:
        print(f"update-template: {error}", file=sys.stderr)
        return 1
    for action in actions:
        print(f"  {action.status:8s} {action.path}{NOTES.get(action.status, '')}")
    if any(action.status != GONE for action in actions):
        print(f"update-template: updated to {commit}, review with 'git diff' and 'git status'")
    else:
        print(f"update-template: nothing to update from {commit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
