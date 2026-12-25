# Questions and Decisions

All questions were answered on 2026-12-25. None is open.

| # | Question | Decision |
| ---: | --- | --- |
| 1 | May an update overwrite the whole `AGENTS.md`? | Yes. Project rules go to a project skill. |
| 2 | May an update change tool versions? | Yes. A version in `.mise/config.toml` wins. |
| 3 | Is `stacks/common` fine for general ignore and attribute rules? | Yes. `init` joins `common` and the stack parts. |
| 4 | What about principles? | Every new project gets the principles from here. They are then changed per project. |
| 5 | Does an update cover skills? | Yes. |
| 6 | Does an update cover linter configs? | Generic ones yes (`.golangci.yml`), project-specific ones no (`.go-arch-lint.yml`). |
| 7 | One update command without options? | Yes. |
| 8 | Which license do new projects get? | EUPL 1.2. |
| 9 | One `.vscode/settings.json` for all stacks? | Yes. Copied once, never updated. |

Added by you:

- The command is `update-template`, because `update` is too generic.
- A TOML file in the project tracks what is updated and what is not, for each stack.
- Daily work in a project must not involve the template. `AGENTS.md`, skills, and guides never
  mention it.

## Choices Made From These Answers

These follow from the decisions, but you did not state them. Correct them if they are wrong.

- **`biome.json` is updated.** It is generic, like `.golangci.yml`. It also names the Biome
  version, which should change together with the tool version.
- **"Local" means in the project and committed.** The file is `.mise/template.toml`. It is not
  a private file like `.mise/config.local.toml`.
- **The project's file wins over the defaults.** If a default changes here later, existing
  projects keep their own choice.
- **`LICENSE` is under `keep`.** A project may change its license without an update undoing it.
