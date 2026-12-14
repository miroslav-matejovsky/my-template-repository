# Project-local file tasks

mise discovers executable scripts in this folder via `task_config.includes` in
`.mise/config.toml`:

- `doctor.py`: template placeholder for project-specific environment checks.

Each script starts with a Python shebang and declares task metadata with `#MISE`
comments. mise exposes names without `.py`, such as `mise run doctor`. Scripts
use Python's standard library and run from the repository root.

Keep scripts executable in Git with `git add --chmod=+x -- .mise/tasks/<name>.py`.
See [development tooling](../../docs/tooling.md) for all tasks and setup details.
