"""Run 'mise outdated' (or 'mise outdated --bump') across all stacks with [tools]."""

import os
from pathlib import Path
import subprocess
import sys
import tomllib
from typing import Optional, Sequence


def project_root() -> Path:
    """Resolve the target project root from MISE_PROJECT_ROOT or cwd."""
    env_root = os.environ.get("MISE_PROJECT_ROOT", "").strip()
    return Path(env_root) if env_root else Path.cwd()


def discover_tool_stacks(root: Path) -> list[Path]:
    """Return stack directories under stacks/ that declare at least one [tools] entry."""
    stacks_dir = root / "stacks"
    if not stacks_dir.is_dir():
        return []

    found: list[Path] = []
    for entry in sorted(stacks_dir.iterdir(), key=lambda path: path.name.lower()):
        if not entry.is_dir():
            continue
        conf_dir = entry / ".mise" / "conf.d"
        if not conf_dir.is_dir():
            continue
        has_tools = False
        for toml_file in sorted(conf_dir.glob("*.toml")):
            data = tomllib.loads(toml_file.read_text(encoding="utf-8"))
            if data.get("tools"):
                has_tools = True
                break
        if has_tools:
            found.append(entry)
    return found


def run_outdated(root: Path, extra_args: Sequence[str]) -> int:
    """Run mise outdated in isolation for each stack declaring [tools]."""
    stacks = discover_tool_stacks(root)
    if not stacks:
        print("outdated-stacks: no stacks with [tools] found")
        return 0

    stacks_dir = str((root / "stacks").resolve())
    exit_code = 0
    for stack in stacks:
        print(f"=== stack: {stack.name} ===", flush=True)
        env = os.environ.copy()
        env["MISE_CEILING_PATHS"] = stacks_dir
        existing_trusted = env.get("MISE_TRUSTED_CONFIG_PATHS", "").strip()
        env["MISE_TRUSTED_CONFIG_PATHS"] = (
            f"{existing_trusted}{os.pathsep}{stacks_dir}" if existing_trusted else stacks_dir
        )
        result = subprocess.run(
            ["mise", "outdated", *extra_args],
            cwd=stack,
            env=env,
            check=False,
        )
        if result.returncode != 0:
            exit_code = result.returncode
    return exit_code


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Forward CLI arguments (such as --bump) to 'mise outdated' per stack."""
    args = list(sys.argv[1:] if argv is None else argv)
    return run_outdated(project_root(), args)


if __name__ == "__main__":
    raise SystemExit(main())
