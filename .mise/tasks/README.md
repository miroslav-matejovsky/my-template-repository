# Project-local file tasks

mise automatically discovers executable scripts in this folder:

- `clean.py`: remove generated artifacts without following directory links or junctions.
- `deadcode.py`: check `./cmd/...` with `deadcode`; fail on findings or tool errors.
- `dev.py`: show a summarized or detailed overview of `dev/`.
- `doctor.py`: template placeholder for project-specific environment checks.
- `gcpr.py`: after a merged pull request, recreate `mirmat-wip` from latest `main`.
- `release.py`: validate clean `main`, push an annotated semver tag, and publish a GitHub release.
- `test.py`: run Go unit tests with `gotestsum`, stream output, and save a UTF-8 log.

Each script starts with a Python shebang and declares task metadata with `#MISE`
comments. mise exposes names without `.py`, such as `mise run clean`. Scripts
use Python's standard library and run from the repository root.

Inline tasks (`default`, `all`, `tidy`, `fmt`, `vet`, `arch-lint`, `lint`, `run`,
`vendor`, `deps`) are defined in `.mise/config.toml`.

Keep scripts executable in Git with `git add --chmod=+x -- .mise/tasks/<name>.py`.
See [development tooling](../../docs/tooling.md) for all tasks and setup details.
