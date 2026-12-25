"""Git and file helpers shared by the scripts in this folder."""

from pathlib import Path
import subprocess


class RepositoryError(ValueError):
    """Git failed, or the repository is not in the required state."""


def run_git(root: Path, *args: str) -> str:
    """Run Git in root and return its output. Failures keep Git's own message."""
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=root,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
    except FileNotFoundError as error:
        raise RepositoryError("Git is required but was not found") from error
    except subprocess.CalledProcessError as error:
        raise RepositoryError(f"git {' '.join(args)} failed: {error.stderr.strip()}") from error
    return completed.stdout


def list_files(root: Path) -> list[str]:
    """Return all files of a repository, new ones included, without files ignored by Git."""
    output = run_git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    paths = sorted({path for path in output.split("\0") if path})
    return [path for path in paths if (root / path).is_symlink() or (root / path).exists()]


def require_clean(root: Path) -> None:
    """Stop when there are uncommitted changes, so that Git can restore every file."""
    status = run_git(root, "status", "--porcelain")
    if status:
        raise RepositoryError(f"commit or stash your changes first:\n{status.rstrip()}")


def write_file(path: Path, content: bytes, mode: int) -> None:
    """Write a file with its permissions and create missing folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    path.chmod(mode)
