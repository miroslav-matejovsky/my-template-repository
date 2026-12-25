# Development tooling

How this repository sets up projects and how to maintain it. The tasks that every project
gets are described in [`.mise/tasks/README.md`](../.mise/tasks/README.md).

## Three kinds of files

| Kind | Where | In a new project |
| --- | --- | --- |
| Shared | Root, listed in `[shared]` of `stacks/template.toml` | Kept |
| Stack | `stacks/common/` and `stacks/<name>/` | Copied into the root |
| Tool | Everything else | Removed |

Shared files are used here and in every project. They must not refer to stack or tool files.

Daily work in a project must not involve the template. Only `.mise/template.toml`,
`.mise/conf.d/00-shared.toml`, and the `update-template` task know about it. `AGENTS.md`,
skills, guides, and documentation in a project never mention it. The tests check both rules.

## File list

`stacks/template.toml` lists every file a new project gets, by its path in the project:

- `[shared]`: files in the root of this repository. A root file that is not listed is a tool
  file.
- `[common]`: files in `stacks/common/`, for every project.
- `[<stack>]`: files in `stacks/<stack>/`. Every file in `stacks/` must be listed.
- `update`: replaced by `update-template`.
- `keep`: copied once, then owned by the project. `README.md`, `.gitignore`, and
  `.gitattributes` must be here, because `init` builds them.
- `requires`: stacks that must come first.

`template-check` fails when the list and the files differ. `init` writes the matching sections
to `.mise/template.toml` in the project.

## Creating a project

`mise run init <stack>` changes a fresh copy of this repository in place:

1. Checks everything first. It stops when `origin` is this repository (`TEMPLATE_REPO`), when
   there are uncommitted changes, when the stack is unknown, and when two stacks provide the
   same file.
2. Deletes all tracked files that are not shared. Files ignored by Git stay.
3. Copies the files from `stacks/common/` and the stack. `.gitignore` and `.gitattributes` are
   joined from all parts. `{{project}}` in `README.md` becomes the folder name.
4. Writes `.mise/template.toml`.

It does not commit. Before the first commit, `git restore . && git clean -fd` brings the copy
back.

## Updating a project

`mise run update-template` in a project clones this repository and runs
`.mise/template/update.py` from the clone. The project only has a small starter script, so
the latest update rules always apply. The path of `update.py` and its single argument, the
project folder, must not change. Every existing project depends on them.

The project's `.mise/template.toml` decides what happens:

| Situation | Result |
| --- | --- |
| Listed under `update` | Replaced |
| Listed under `keep` | Not touched |
| New `update` file here, project has no such file | `added`, and listed under `update` |
| New `update` file here, project has its own | `kept`, and listed under `keep` |
| New `keep` file here | Not copied |
| Listed under `update`, but no longer part of the template | `gone`, reported until its line is removed |

The task requires a clean Git state. Review with `git diff`, undo a file with
`git restore <path>`.

Useful in a project:

- Stop updates of a file: move its line to `keep`.
- Pin a tool version or change a task: define it in `.mise/config.toml`.
- Project rules for agents: write a skill, for example `.agents/skills/project/SKILL.md`.
  Rules written into `AGENTS.md` are lost with the next update, unless it is under `keep`.
- `work/issues/README.md` and `work/backlog/README.md` contain lists of the project. Restore
  them after an update, or move them to `keep`.
- Add `phoenix` to an `elixir` project: add `[phoenix]` with empty `update` and `keep` lists.
  Its part of `.gitignore` must be added by hand.
- Use another source: set `TEMPLATE_REPO` or `TEMPLATE_BRANCH` in `.mise/config.local.toml`.

## Tasks of this repository

Defined in `.mise/config.toml`, with scripts in `.mise/template/`.

| Task | Behavior |
| --- | --- |
| `all` | Runs `clean` and `template-check`. |
| `init` | Turns a fresh copy of this repository into a project. |
| `template-check` | Validates Python syntax, TOML/JSON/JSONC configs, skill frontmatter, task shebangs and executable bits, LF line endings, the file list, and the `.claude/skills` symlink. Runs the unit tests, which build a project for every stack. |
| `outdated-stacks` | Runs `mise outdated` in isolation for every stack that declares `[tools]`. Pass `--bump` to raise versions. |

Run `mise outdated --bump` for the tools of this repository itself.

## mise configuration

- `.mise/config.toml` belongs to one repository. Here it holds the tasks above. In a project
  it holds the project's own settings.
- `.mise/conf.d/00-shared.toml` is shared: Python version, template address, default task.
- `.mise/conf.d/<stack>.toml` exists only in projects.

mise reads `conf.d/` by name, and later files win. The prefix `00-` therefore lets stacks
override shared settings. `.mise/config.toml` wins over all of `conf.d/`.

## Line endings

`.gitattributes` sets `* text=auto eol=lf` here and in every project. Without it, Git may
write CRLF into a clone, and template updates would report changes that are not real.
