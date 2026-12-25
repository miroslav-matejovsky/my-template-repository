#!/usr/bin/env python
#MISE description="Replace the files listed under update in .mise/template.toml"
"""Clone the template and run its update script on this project.

The script in the clone does all the work, so projects always use its latest version.
"""

import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main() -> int:
    """Run .mise/template/update.py from a fresh clone and return its exit code."""
    root = Path(os.environ.get("MISE_PROJECT_ROOT", "").strip() or Path.cwd())
    if not (root / ".mise" / "template.toml").is_file():
        print("update-template: .mise/template.toml is missing, this is not a project", file=sys.stderr)
        return 1
    repo = os.environ.get("TEMPLATE_REPO", "").strip()
    branch = os.environ.get("TEMPLATE_BRANCH", "").strip()
    if not repo or not branch:
        print("update-template: set TEMPLATE_REPO and TEMPLATE_BRANCH", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="template-") as folder:
        clone = ["git", "clone", "--quiet", "--depth", "1", "--branch", branch, "-c", "core.symlinks=false"]
        if subprocess.run([*clone, repo, folder], check=False).returncode != 0:
            print(f"update-template: cannot clone branch '{branch}' of {repo}", file=sys.stderr)
            return 1
        script = Path(folder, ".mise", "template", "update.py")
        return subprocess.run([sys.executable, "-B", str(script), str(root)], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
