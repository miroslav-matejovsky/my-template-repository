"""Turn a fresh copy of this repository into a project: mise run init <stack>.

Keeps the shared files, replaces everything else with the files of the chosen stack, and
writes .mise/template.toml. Everything is checked and read before the first change.

A fresh copy and this repository look the same, so running this here by mistake would delete
most of it. Two checks prevent that: origin must not be the template itself, and there must be
no uncommitted changes.
"""

from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import sys
from typing import Mapping, Optional, Sequence
from urllib.parse import urlsplit

from manifest import (
    COMMON,
    DEFAULTS_PATH,
    JOINED_FILES,
    PROJECT_PATH,
    SHARED,
    ManifestError,
    Section,
    format_manifest,
    load_manifest,
    resolve_sections,
    source_path,
)
from repository import RepositoryError, require_clean, run_git, write_file

TOOL_DIR = ".mise/template"
# Replaced by the folder name in the README.md of a new project.
PROJECT_NAME = b"{{project}}"

NEXT_STEPS = f"""\
Next steps:
  1. Review {PROJECT_PATH}. It lists what template updates replace.
  2. Adjust docs/principles/ to the project.
  3. Create or adapt the application, then run 'mise run all'.
  4. Review and commit the changes."""


@dataclass(frozen=True)
class ProjectFile:
    """Content and permissions of a file to write."""

    content: bytes
    mode: int


def repository_id(url: str) -> str:
    """Return host/owner/name, so that SSH and HTTPS addresses of a repository are equal.

    A local path is returned unchanged.
    """
    address = url.strip()
    if "://" in address:
        parts = urlsplit(address)
        host, path = parts.hostname or "", parts.path
    elif ":" in address:
        user_and_host, _, path = address.partition(":")
        host = user_and_host.rpartition("@")[2]
    else:
        return address
    return f"{host}/{path.strip('/').removesuffix('.git')}".lower()


def check_preconditions(root: Path, template_repo: str) -> None:
    """Stop in this repository itself and when Git could not restore deleted files."""
    if "origin" in run_git(root, "remote").split():
        origin = run_git(root, "remote", "get-url", "origin").strip()
        if repository_id(origin) == repository_id(template_repo):
            raise RepositoryError(
                f"origin is the template itself ({origin}); run this only in a new project"
            )
    require_clean(root)


def collect_files(
    root: Path, manifest: Mapping[str, Section], sections: Sequence[str]
) -> dict[str, ProjectFile]:
    """Read all files that come from stacks/.

    The parts of JOINED_FILES are joined. Other files must come from one section only.
    """
    owners = {path: SHARED for path in manifest[SHARED].files}
    files: dict[str, ProjectFile] = {}
    for section in sections:
        if section == SHARED:
            continue
        for path in manifest[section].files:
            source = source_path(root, section, path)
            content = source.read_bytes()
            if path in owners:
                if path not in JOINED_FILES or path not in files:
                    raise ManifestError(f"{path} comes from both '{owners[path]}' and '{section}'")
                content = files[path].content + b"\n" + content
            owners[path] = section
            files[path] = ProjectFile(content, source.stat().st_mode)
    return files


def _delete_tool_files(root: Path, shared: Sequence[str]) -> None:
    """Delete tracked files that are not shared, and the folders that become empty."""
    tracked = [path for path in run_git(root, "ls-files", "-z").split("\0") if path]
    # Python's cache is not tracked and would keep the folder alive.
    shutil.rmtree(root / TOOL_DIR / "__pycache__", ignore_errors=True)
    for path in sorted(set(tracked) - set(shared)):
        target = root / path
        target.unlink()
        for folder in target.parents:
            if folder == root or any(folder.iterdir()):
                break
            folder.rmdir()


def init_project(root: Path, stacks: Sequence[str], template_repo: str) -> list[str]:
    """Create the project in place and return its sections."""
    manifest = load_manifest(root / DEFAULTS_PATH)
    sections = resolve_sections(manifest, stacks)
    check_preconditions(root, template_repo)
    files = collect_files(root, manifest, sections)
    if "README.md" in files:
        readme = files["README.md"]
        name = root.resolve().name.encode("utf-8")
        files["README.md"] = ProjectFile(readme.content.replace(PROJECT_NAME, name), readme.mode)
    file_list = format_manifest({name: manifest[name] for name in sections})

    _delete_tool_files(root, manifest[SHARED].files)
    for path, file in files.items():
        write_file(root / path, file.content, file.mode)
    write_file(root / PROJECT_PATH, file_list.encode("utf-8"), 0o644)
    return sections


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Set up the project for the stacks given as arguments."""
    stacks = list(sys.argv[1:] if argv is None else argv)
    root = Path(os.environ.get("MISE_PROJECT_ROOT", "").strip() or Path.cwd())
    template_repo = os.environ.get("TEMPLATE_REPO", "").strip()
    try:
        if not template_repo:
            raise RepositoryError("TEMPLATE_REPO is not set; run this with 'mise run init <stack>'")
        sections = init_project(root, stacks, template_repo)
    except (ManifestError, RepositoryError, OSError) as error:
        print(f"init: {error}", file=sys.stderr)
        return 1
    print(f"init: project created for {', '.join(name for name in sections if name not in (SHARED, COMMON))}")
    print(NEXT_STEPS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
