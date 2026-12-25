"""The file list: what a project gets from this repository and what updates replace.

The list exists twice, in the same format:

- stacks/template.toml in this repository holds the defaults for every stack.
- .mise/template.toml in a project holds the sections of its own stacks.

Each section names its files by the path they have in a project:

- [shared]: files in the root of this repository that are also part of every project.
- [<name>]: files in stacks/<name>/.
- update: replaced by `mise run update-template`.
- keep: copied once by `mise run init`, then owned by the project.
- requires: stacks that must come first. Only in stacks/template.toml.
"""

from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import tomllib
from typing import Mapping, Sequence

from repository import list_files

SHARED = "shared"
COMMON = "common"
STACKS_DIR = "stacks"
DEFAULTS_PATH = "stacks/template.toml"
PROJECT_PATH = ".mise/template.toml"

# Built by init from several parts or with the project name. A plain copy would be wrong, so
# updates must never replace them.
JOINED_FILES = (".gitignore", ".gitattributes")
BUILT_FILES = (*JOINED_FILES, "README.md")

PROJECT_HEADER = """\
# Files this project got from the template.
# update: replaced by `mise run update-template`.
# keep:   never touched. Move a line here to stop its updates.
# Comments you add are lost when update-template adds a new file to the list.
"""


@dataclass(frozen=True)
class Section:
    """Files from one source, by their path in a project."""

    update: tuple[str, ...]
    keep: tuple[str, ...]
    requires: tuple[str, ...] = ()

    @property
    def files(self) -> tuple[str, ...]:
        """All files of the section."""
        return self.update + self.keep


class ManifestError(ValueError):
    """The file list is missing, invalid, or does not fit the request."""


def _string_list(source: str, values: dict[str, object], key: str) -> tuple[str, ...]:
    value = values[key]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ManifestError(f"{source}: '{key}' must be a list of strings")
    return tuple(value)


def _check_path(source: str, path: str) -> None:
    """Accept only normalized relative paths with forward slashes."""
    posix = PurePosixPath(path)
    if (
        not path
        or "\\" in path
        or posix.is_absolute()
        or PureWindowsPath(path).drive
        or ".." in posix.parts
        or posix.as_posix() != path
    ):
        raise ManifestError(f"{source}: invalid path '{path}', expected a relative path with '/'")


def _parse_section(source: str, values: object) -> Section:
    if not isinstance(values, dict):
        raise ManifestError(f"{source}: expected a section with 'update' and 'keep'")
    unknown = sorted(set(values) - {"update", "keep", "requires"})
    if unknown:
        raise ManifestError(f"{source}: unknown key '{unknown[0]}'")
    for key in ("update", "keep"):
        if key not in values:
            raise ManifestError(f"{source}: missing '{key}'")
    section = Section(
        update=_string_list(source, values, "update"),
        keep=_string_list(source, values, "keep"),
        requires=_string_list(source, {"requires": [], **values}, "requires"),
    )
    seen: set[str] = set()
    for path in section.files:
        _check_path(source, path)
        if path in seen:
            raise ManifestError(f"{source}: '{path}' is listed twice")
        seen.add(path)
        if path in BUILT_FILES and path in section.update:
            raise ManifestError(f"{source}: '{path}' is built by init and must be under 'keep'")
    return section


def load_manifest(path: Path) -> dict[str, Section]:
    """Read and validate a file list. Sections keep their order in the file."""
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ManifestError(f"{path}: file list is missing") from error
    except tomllib.TOMLDecodeError as error:
        raise ManifestError(f"{path}: invalid TOML: {error}") from error
    return {name: _parse_section(f"{path} [{name}]", values) for name, values in data.items()}


def source_path(template_root: Path, section: str, relative: str) -> Path:
    """Return where this repository stores a file of a section."""
    if section == SHARED:
        return template_root / relative
    return template_root / STACKS_DIR / section / relative


def resolve_sections(manifest: Mapping[str, Section], stacks: Sequence[str]) -> list[str]:
    """Return the sections of a project: shared, common, and each stack after its requirements."""
    available = [name for name in manifest if name not in (SHARED, COMMON)]
    if not stacks:
        raise ManifestError(f"name a stack: {', '.join(available)}")
    resolved = [name for name in (SHARED, COMMON) if name in manifest]
    for stack in stacks:
        if stack not in available:
            raise ManifestError(f"unknown stack '{stack}', expected one of: {', '.join(available)}")
        for name in (*manifest[stack].requires, stack):
            if name not in resolved:
                resolved.append(name)
    return resolved


def format_manifest(sections: Mapping[str, Section]) -> str:
    """Return the text of a project's file list. Paths are sorted, 'requires' is left out."""
    lines = [PROJECT_HEADER]
    for name, section in sections.items():
        lines.append(f"[{name}]")
        for key, paths in (("update", section.update), ("keep", section.keep)):
            if paths:
                lines += [f"{key} = [", *(f"  {json.dumps(path, ensure_ascii=False)}," for path in sorted(paths)), "]"]
            else:
                lines.append(f"{key} = []")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def check_manifest(root: Path) -> list[str]:
    """Compare stacks/template.toml with the files on disk and return one message per problem."""
    try:
        sections = load_manifest(root / DEFAULTS_PATH)
    except ManifestError as error:
        return [str(error)]

    files = set(list_files(root))
    folders = {path.split("/")[1] for path in files if path.startswith("stacks/") and path.count("/") > 1}
    errors: list[str] = []

    if SHARED not in sections:
        errors.append(f"{DEFAULTS_PATH}: missing section [{SHARED}]")
    for name in sorted(folders - set(sections)):
        errors.append(f"stacks/{name}: folder has no section in {DEFAULTS_PATH}")
    for name, section in sections.items():
        if name != SHARED and name not in folders:
            errors.append(f"{DEFAULTS_PATH}: section [{name}] has no folder in stacks/")
            continue
        for required in section.requires:
            if required not in sections:
                errors.append(f"{DEFAULTS_PATH} [{name}]: requires unknown stack '{required}'")
        prefix = "" if name == SHARED else f"{STACKS_DIR}/{name}/"
        listed = {prefix + path for path in section.files}
        for path in sorted(listed - files):
            errors.append(f"{path}: listed in {DEFAULTS_PATH} [{name}] but missing or ignored by Git")
        if name != SHARED:
            present = {path for path in files if path.startswith(prefix)}
            for path in sorted(present - listed):
                errors.append(f"{path}: not listed in {DEFAULTS_PATH} [{name}]")
    return errors
