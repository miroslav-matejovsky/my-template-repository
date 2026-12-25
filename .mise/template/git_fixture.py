"""Temporary Git repositories for the tests in this folder."""

import os
from pathlib import Path
import shutil
import subprocess

from repository import list_files

TOOL_ROOT = Path(__file__).resolve().parents[2]


def git(repo: Path, *args: str) -> str:
    """Run Git in repo without the user's own Git configuration and return its output."""
    env = dict(os.environ)
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    completed = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=env,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    return completed.stdout


def commit_all(repo: Path, message: str) -> None:
    """Commit every change in repo."""
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message)


def init_repo(repo: Path) -> None:
    """Create a Git repository on branch main and commit all existing files."""
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test User")
    git(repo, "config", "commit.gpgsign", "false")
    commit_all(repo, "initial")


def copy_template(destination: Path) -> None:
    """Create a fresh copy of this repository, as GitHub does for a new project.

    The copy has the current files, one commit, and no origin.
    """
    for path in list_files(TOOL_ROOT):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(TOOL_ROOT / path, target, follow_symlinks=False)
    init_repo(destination)
