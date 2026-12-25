"""Validate template repository configs, scripts, skills, and unit tests."""

import ast
import json
import os
from pathlib import Path
import re
import sys
import tomllib
import unittest

import manifest
import repository

FRONT_MATTER_LINE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")


def project_root() -> Path:
    """Resolve the target project root from MISE_PROJECT_ROOT or cwd."""
    env_root = os.environ.get("MISE_PROJECT_ROOT", "").strip()
    return Path(env_root) if env_root else Path.cwd()


def parse_jsonc(text: str) -> object:
    """Parse JSON with // and /* */ comments stripped outside string literals."""
    result: list[str] = []
    index = 0
    length = len(text)
    in_string = False

    while index < length:
        char = text[index]
        if in_string:
            result.append(char)
            if char == "\\" and index + 1 < length:
                index += 1
                result.append(text[index])
            elif char == '"':
                in_string = False
            index += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            index += 1
            continue

        if char == "/" and index + 1 < length and text[index + 1] == "/":
            index += 2
            while index < length and text[index] != "\n":
                index += 1
            continue

        if char == "/" and index + 1 < length and text[index + 1] == "*":
            index += 2
            while index + 1 < length and not (text[index] == "*" and text[index + 1] == "/"):
                index += 1
            index += 2
            continue

        result.append(char)
        index += 1

    return json.loads("".join(result))


def read_json(path: Path) -> object:
    """Parse a JSON file. Comments are allowed only where the tool that reads the file accepts them."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".jsonc" or path.name == "tsconfig.json" or path.parent.name == ".vscode":
        return parse_jsonc(text)
    return json.loads(text)


def _parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    metadata: dict[str, str] = {}
    for end in range(1, len(lines)):
        if lines[end].strip() in ("---", "..."):
            for raw in lines[1:end]:
                entry = raw.strip()
                if not entry or entry.startswith("#"):
                    continue
                match = FRONT_MATTER_LINE.match(entry)
                if match:
                    key = match.group(1).lower()
                    value = match.group(2).strip().strip('"').strip("'")
                    if value:
                        metadata[key] = value
            return metadata
    return {}


def _rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _check_python_files(root: Path, errors: list[str]) -> None:
    search_roots = [root / ".mise", root / "stacks"]
    for base in search_roots:
        if not base.exists():
            continue
        for py_file in sorted(base.rglob("*.py")):
            raw = py_file.read_bytes()
            rel = _rel(py_file, root)
            try:
                source = raw.decode("utf-8")
                ast.parse(source, filename=rel)
            except (UnicodeDecodeError, SyntaxError) as error:
                errors.append(f"{rel}: invalid Python syntax: {error}")

            if py_file.parent.name == "tasks":
                first_line = raw.splitlines()[0] if raw else b""
                if first_line != b"#!/usr/bin/env python":
                    errors.append(f"{rel}: mise task must start with '#!/usr/bin/env python' shebang")
                if sys.platform != "win32" and not os.access(py_file, os.X_OK):
                    errors.append(f"{rel}: mise task must be executable")


def _check_toml_files(root: Path, errors: list[str]) -> None:
    for base in (root / ".mise", root / "stacks"):
        if not base.exists():
            continue
        for toml_file in sorted(base.rglob("*.toml")):
            rel = _rel(toml_file, root)
            try:
                tomllib.loads(toml_file.read_text(encoding="utf-8"))
            except (OSError, tomllib.TOMLDecodeError) as error:
                errors.append(f"{rel}: invalid TOML: {error}")


def _check_json_files(root: Path, errors: list[str]) -> None:
    json_paths: list[Path] = []
    vscode_settings = root / ".vscode" / "settings.json"
    if vscode_settings.is_file():
        json_paths.append(vscode_settings)
    for base in (root / ".claude", root / "stacks"):
        if base.exists():
            json_paths.extend(sorted([*base.rglob("*.json"), *base.rglob("*.jsonc")]))

    for path in json_paths:
        try:
            read_json(path)
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{_rel(path, root)}: invalid JSON: {error}")


def _check_skills(root: Path, errors: list[str]) -> None:
    skill_files: list[Path] = []
    for base in (root / ".agents" / "skills", root / "stacks"):
        if base.exists():
            skill_files.extend(sorted(base.rglob("SKILL.md")))

    seen_names: dict[str, str] = {}
    for skill_file in skill_files:
        rel = _rel(skill_file, root)
        meta = _parse_frontmatter(skill_file.read_text(encoding="utf-8"))
        name = meta.get("name", "")
        description = meta.get("description", "")
        if not name:
            errors.append(f"{rel}: missing frontmatter 'name'")
        elif name != skill_file.parent.name:
            errors.append(
                f"{rel}: frontmatter name '{name}' does not match folder '{skill_file.parent.name}'"
            )
        elif name in seen_names:
            errors.append(
                f"{rel}: duplicate skill name '{name}' (already defined at {seen_names[name]})"
            )
        else:
            seen_names[name] = rel
        if not description:
            errors.append(f"{rel}: missing frontmatter 'description'")


def _check_stacks_and_symlinks(root: Path, errors: list[str]) -> None:
    stacks_dir = root / "stacks"
    if stacks_dir.is_dir():
        for entry in sorted(stacks_dir.iterdir()):
            if entry.name != manifest.COMMON and (entry / "README.md").exists():
                errors.append(
                    f"stacks/{entry.name}/README.md: remove it, the project README.md comes "
                    f"from stacks/{manifest.COMMON}"
                )

    claude_skills = root / ".claude" / "skills"
    if not claude_skills.is_symlink():
        errors.append(".claude/skills: expected symlink to ../.agents/skills")
    else:
        target = os.readlink(claude_skills).replace("\\", "/")
        if target != "../.agents/skills":
            errors.append(f".claude/skills: symlink target is '{target}', expected '../.agents/skills'")


def _check_line_endings(root: Path, errors: list[str]) -> None:
    for rel in repository.list_files(root):
        path = root / rel
        if path.is_symlink():
            continue
        raw = path.read_bytes()
        if b"\r\n" in raw and b"\0" not in raw:
            errors.append(f"{rel}: must use LF line endings")


def validate_repo(root: Path) -> list[str]:
    """Run all static checks on a Git repository and return a list of error messages."""
    errors: list[str] = []
    _check_python_files(root, errors)
    _check_toml_files(root, errors)
    _check_json_files(root, errors)
    _check_skills(root, errors)
    _check_stacks_and_symlinks(root, errors)
    _check_line_endings(root, errors)
    errors.extend(manifest.check_manifest(root))
    return errors


def run_unit_tests(template_dir: Path) -> bool:
    """Run unit tests located in .mise/template/."""
    if not template_dir.is_dir():
        return True
    suite = unittest.defaultTestLoader.discover(str(template_dir), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


def main() -> int:
    """Validate repository structure/configs and execute template unit tests."""
    root = project_root()
    errors = validate_repo(root)
    if errors:
        print("template-check: validation errors found:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("template-check: static checks passed")
    if not run_unit_tests(root / ".mise" / "template"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
