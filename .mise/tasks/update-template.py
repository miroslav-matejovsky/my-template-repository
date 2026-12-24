#!/usr/bin/env python
#MISE description="Update dev/ READMEs (excluding principles) and local template skills from template main"
#MISE raw_args=true
"""Replace local dev/ READMEs and existing template skills from the template repository.

Scope:
- dev: replaces dev/README.md and dev/<folder>/README.md for every subfolder under
  template dev/ except dev/principles/ (which stays completely out of sync).
- skills: replaces each local .agents/skills/<name>/ directory that matches a skill in
  the template repository (root .agents/skills/ or stacks/*/.agents/skills/). Never
  auto-installs new skills and preserves project-specific skills.
"""

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
from typing import Callable, Optional, Sequence

DEFAULT_REPO = "https://github.com/miroslav-matejovsky/template-repository.git"
DEFAULT_BRANCH = "main"
EXCLUDED_DEV_DIRS = frozenset({"principles"})
TARGETS = ("all", "dev", "skills")


@dataclass(frozen=True)
class UpdateAction:
    """Single file or skill directory outcome reported by an update run."""

    path: str
    status: str


@dataclass(frozen=True)
class UpdateResult:
    """Summary of a completed update-template run."""

    repo: str
    branch: str
    commit: str
    actions: tuple[UpdateAction, ...]


def project_root() -> Path:
    """Resolve the target project root from MISE_PROJECT_ROOT or cwd."""
    env_root = os.environ.get("MISE_PROJECT_ROOT", "").strip()
    return Path(env_root) if env_root else Path.cwd()


def is_template_repo(root: Path) -> bool:
    """Return True when root looks like the template repository itself."""
    return (root / "stacks").is_dir() and (root / ".mise" / "template").is_dir()


def resolve_repo(cli_repo: Optional[str]) -> str:
    """Resolve the template repository URL from CLI flag, env var, or default."""
    value = cli_repo if cli_repo is not None else os.environ.get("TEMPLATE_REPO", DEFAULT_REPO)
    value = value.strip()
    if not value:
        raise ValueError("TEMPLATE_REPO must not be empty")
    return value


def resolve_branch(cli_branch: Optional[str]) -> str:
    """Resolve the template branch from CLI flag, env var, or default."""
    value = cli_branch if cli_branch is not None else os.environ.get("TEMPLATE_BRANCH", DEFAULT_BRANCH)
    value = value.strip()
    if not value:
        raise ValueError("TEMPLATE_BRANCH must not be empty")
    return value


def _make_writable(func: Callable[[str], None], path: str, exc: BaseException) -> None:
    if not isinstance(exc, PermissionError):
        raise exc
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    func(path)


def _rmtree(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path, onexc=_make_writable)


def _ensure_within_root(path: Path, root: Path) -> None:
    if path.is_symlink() or path.is_junction():
        raise ValueError(f"refusing to overwrite symlink or junction: {path}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"target path escapes repository root: {path}")


def _clone_source(repo: str) -> str:
    if "://" not in repo and not repo.startswith("git@"):
        candidate = Path(repo)
        if candidate.is_dir():
            return candidate.resolve().as_uri()
    return repo


def _run_git(cwd: Path, *args: str) -> str:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except FileNotFoundError as error:
        raise ValueError("git is required to update files from the template repository") from error
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or "").strip()
        raise ValueError(f"git {' '.join(args)} failed: {detail}") from error
    return completed.stdout.strip()


def collect_dev_files(template_root: Path) -> list[Path]:
    """Return relative paths of template dev/ READMEs to sync (excluding principles)."""
    dev_dir = template_root / "dev"
    if not dev_dir.is_dir():
        return []

    selected: list[Path] = []
    root_readme = dev_dir / "README.md"
    if root_readme.is_file():
        selected.append(Path("dev") / "README.md")

    for entry in sorted(dev_dir.iterdir(), key=lambda item: item.name.lower()):
        if not entry.is_dir() or entry.name.startswith(".") or entry.name in EXCLUDED_DEV_DIRS:
            continue
        if (entry / "README.md").is_file():
            selected.append(Path("dev") / entry.name / "README.md")

    return selected


def discover_template_skills(template_root: Path) -> dict[str, Path]:
    """Map skill name -> directory across template root .agents/skills and stacks/."""
    skill_roots: list[Path] = []
    root_skills = template_root / ".agents" / "skills"
    if root_skills.is_dir():
        skill_roots.append(root_skills)

    stacks_dir = template_root / "stacks"
    if stacks_dir.is_dir():
        for stack in sorted(stacks_dir.iterdir(), key=lambda item: item.name.lower()):
            stack_skills = stack / ".agents" / "skills"
            if stack.is_dir() and stack_skills.is_dir():
                skill_roots.append(stack_skills)

    catalog: dict[str, Path] = {}
    for base in skill_roots:
        for entry in sorted(base.iterdir(), key=lambda item: item.name.lower()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            if not (entry / "SKILL.md").is_file():
                continue
            if entry.name in catalog:
                raise ValueError(
                    f"duplicate template skill '{entry.name}': "
                    f"{catalog[entry.name]} and {entry}"
                )
            catalog[entry.name] = entry

    return catalog


def _dir_snapshot(directory: Path) -> dict[str, bytes]:
    snapshot: dict[str, bytes] = {}
    for item in sorted(directory.rglob("*")):
        if item.is_file():
            rel = item.relative_to(directory).as_posix()
            snapshot[rel] = item.read_bytes()
    return snapshot


def sync_dev(root: Path, template_root: Path, *, dry_run: bool = False) -> list[UpdateAction]:
    """Replace dev/README.md and non-principles dev/<folder>/README.md files."""
    actions: list[UpdateAction] = []
    for rel in collect_dev_files(template_root):
        src = template_root / rel
        dst = root / rel
        _ensure_within_root(dst, root)
        src_bytes = src.read_bytes()
        if not dst.exists():
            status = "added"
            if not dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src_bytes)
        elif dst.read_bytes() == src_bytes:
            status = "unchanged"
        else:
            status = "updated"
            if not dry_run:
                dst.write_bytes(src_bytes)
        actions.append(UpdateAction(path=rel.as_posix(), status=status))
    return actions


def sync_skills(root: Path, template_root: Path, *, dry_run: bool = False) -> list[UpdateAction]:
    """Replace locally existing .agents/skills/<name>/ directories found in the template."""
    local_skills_dir = root / ".agents" / "skills"
    if not local_skills_dir.is_dir():
        return []

    catalog = discover_template_skills(template_root)
    actions: list[UpdateAction] = []
    for entry in sorted(local_skills_dir.iterdir(), key=lambda item: item.name.lower()):
        if entry.name.startswith(".") or not entry.is_dir():
            continue
        rel = (Path(".agents") / "skills" / entry.name).as_posix()
        src_dir = catalog.get(entry.name)
        if src_dir is None:
            actions.append(UpdateAction(path=rel, status="preserved"))
            continue

        _ensure_within_root(entry, root)
        if _dir_snapshot(src_dir) == _dir_snapshot(entry):
            status = "unchanged"
        else:
            status = "updated"
            if not dry_run:
                _rmtree(entry)
                shutil.copytree(src_dir, entry)
        actions.append(UpdateAction(path=rel, status=status))
    return actions


def update_template(
    root: Path,
    *,
    target: str = "all",
    repo: Optional[str] = None,
    branch: Optional[str] = None,
    dry_run: bool = False,
    force: bool = False,
) -> UpdateResult:
    """Clone the template branch and sync requested target files into root."""
    if target not in TARGETS:
        raise ValueError(f"invalid target '{target}', expected one of: {', '.join(TARGETS)}")

    root = root.resolve()
    if is_template_repo(root):
        raise ValueError("cannot run update-template inside the template repository itself")

    repo_url = resolve_repo(repo)
    branch_name = resolve_branch(branch)

    if not dry_run and not force:
        check_paths: list[str] = []
        if target in ("all", "dev"):
            check_paths.append("dev")
        if target in ("all", "skills"):
            check_paths.append(".agents/skills")
        status = _run_git(root, "status", "--porcelain", "--", *check_paths)
        if status:
            raise ValueError(
                f"target path has uncommitted changes (commit first or pass --force):\n{status}"
            )

    tmp_dir = Path(tempfile.mkdtemp(prefix="template-update-"))
    try:
        _run_git(
            root,
            "clone",
            "--depth",
            "1",
            "--branch",
            branch_name,
            "--single-branch",
            "-c",
            "core.symlinks=false",
            _clone_source(repo_url),
            str(tmp_dir),
        )
        commit = _run_git(tmp_dir, "rev-parse", "--short", "HEAD")

        actions: list[UpdateAction] = []
        if target in ("all", "dev"):
            actions.extend(sync_dev(root, tmp_dir, dry_run=dry_run))
        if target in ("all", "skills"):
            actions.extend(sync_skills(root, tmp_dir, dry_run=dry_run))
    finally:
        _rmtree(tmp_dir)

    return UpdateResult(
        repo=repo_url,
        branch=branch_name,
        commit=commit,
        actions=tuple(actions),
    )


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for update-template."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "target",
        nargs="?",
        choices=TARGETS,
        default="all",
        help="what to update: all (default), dev, or skills",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show planned updates without modifying any files",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite even when target paths have uncommitted git changes",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help=f"template repository URL or local path (default: TEMPLATE_REPO or {DEFAULT_REPO})",
    )
    parser.add_argument(
        "--branch",
        default=None,
        help=f"template branch name (default: TEMPLATE_BRANCH or {DEFAULT_BRANCH})",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None, root: Optional[Path] = None) -> int:
    """Parse arguments, run template update, and print the summary."""
    parser = build_parser()
    arguments = parser.parse_args(argv)
    base = root if root is not None else project_root()
    try:
        result = update_template(
            base,
            target=arguments.target,
            repo=arguments.repo,
            branch=arguments.branch,
            dry_run=arguments.dry_run,
            force=arguments.force,
        )
    except (ValueError, OSError) as error:
        parser.exit(1, f"update-template: {error}\n")

    prefix = "[dry-run] " if arguments.dry_run else ""
    print(f"{prefix}template source: {result.repo} ({result.branch} @ {result.commit})")
    if not result.actions:
        print("  (no matching files to update)")
        return 0
    for action in result.actions:
        print(f"  {action.status:9s} {action.path}")
    if not arguments.dry_run and any(a.status in ("added", "updated") for a in result.actions):
        print("Review changes with 'git diff'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
