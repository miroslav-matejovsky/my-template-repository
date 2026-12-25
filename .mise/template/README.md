# Template Maintenance Scripts

Scripts used only inside this template repository via `.mise/conf.d/template.toml`.
Remove this directory and `.mise/conf.d/template.toml` when setting up a derived project.

- `check.py`: validates Python syntax, TOML/JSON/JSONC configs, skill frontmatter,
  mise task shebangs/LF/executable permissions, stack root layout, `.claude/skills`
  symlink, and runs unit tests.
- `outdated_stacks.py`: runs `mise outdated` (with optional `--bump`) in isolation for
  every stack under `stacks/` that declares `[tools]`.
- `test_template.py`: unit tests for template validation, stack outdated checks, `clean`,
  `work`, and `update-template`.
