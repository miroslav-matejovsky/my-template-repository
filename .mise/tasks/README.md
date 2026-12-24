# Project-local file tasks

mise automatically discovers executable scripts in this folder:

- `clean.py`: remove generated artifacts without following directory links or junctions.
- `dev.py`: show a summarized or detailed overview of `dev/`.
- `doctor.py`: template placeholder for project-specific environment checks.
- `gcpr.py`: after a merged pull request, recreate `mirmat-wip` from latest `main`.
- `release.py`: validate clean `main`, push an annotated semver tag, and publish a GitHub release.
- `update-template.py`: replace local `dev/` READMEs (excluding `dev/principles/`) and
  locally existing template skills from the template repository's `main` branch.
  `.mise/config.toml` also defines `update-dev` and `update-skills` shortcuts.

Language-specific file tasks (such as `test.py` or Go's `deadcode.py`) live in
`stacks/<name>/.mise/tasks/` and are copied here when setting up a project from a stack.

Each script starts with a Python shebang and declares task metadata with `#MISE`
comments. mise exposes names without `.py`, such as `mise run clean`. Scripts use
Python's standard library and run from the repository root.

Inline tasks are defined in `.mise/config.toml` and `.mise/conf.d/*.toml`.

Keep scripts executable in Git with `git add --chmod=+x -- .mise/tasks/<name>.py`.
See [development tooling](../../docs/tooling.md) and [stacks](../../stacks/README.md)
for all tasks and setup details.
