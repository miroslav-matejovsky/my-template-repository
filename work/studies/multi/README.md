# Study: Turning This Repository Into a Project Setup Tool

How to transform this repository so that it sets up new projects for a chosen stack and
later supplies them with updates, without mixing its own files with theirs.

Related files:

- [summary.md](summary.md): the short version.
- [open-questions.md](open-questions.md): the questions and the decisions made.
- [plan.md](plan.md): high-level path. The executable plan is in [`work/plans/project-setup/`](../../plans/project-setup/README.md).
- [evidence/repo-inventory.md](evidence/repo-inventory.md): where each of today's 57 files goes (commit `9666640`).
- [evidence/experiments.md](evidence/experiments.md): what was tried in a scratch copy and what happened.

## 1. Words Used Here

This repository creates other repositories, so "the project" is ambiguous. This study uses:

| Word | Meaning |
| --- | --- |
| **tool repo** | This repository. |
| **new project** | A repository created from the tool repo. |
| **tool file** | Used only by the tool repo. Must never reach a new project. |
| **shared file** | Used by both, same content in both. Example: `AGENTS.md`. |
| **stack file** | Useless here, needed in a new project. Example: `.golangci.yml`. |

## 2. Goal

1. Create a new project from the tool repo. All files are copied.
2. Run one mise task with the stack name.
3. The new project has shared files and its stack files. Nothing else is left.
4. Later, one mise task updates `AGENTS.md`, the `work/` guides, and the stack's tasks, skills,
   and generic linter configs.
5. A TOML file in each project shows what will be updated and what will not.
6. A new project starts with the principles from here. Changes to them are made per project.
7. Updates stay simple. Some manual cleanup afterwards is fine.

## 3. What Is Wrong Today

The root folder does two jobs. It is the tool repo's own project, and it is the content of
every new project. Following today's manual steps for `go` gives this result
([experiment 1](evidence/experiments.md#1-todays-manual-setup)):

- The new project keeps the tool repo's `README.md`, `.todo` items, `docs/tooling.md`, and any
  studies in `work/`.
- 9 links point to files that no longer exist.
- `.gitignore` and `.gitattributes` carry rules for every language, including Rust, which
  has no stack here.
- Claude settings, the skills table, and the README need manual edits.

Three more problems matter for the transformation:

- **`main` is outdated.** New projects and updates both use `main`, but `main` still holds
  the old Go-only template without `stacks/` and `work/`. An update from it changes nothing.
- **Line endings are not fixed.** 27 files in this working copy have Windows line endings.
  An update then marks files as changed in the new project although no text differs.
- **Shared files point to tool files.** `.agents/README.md` and `.mise/tasks/README.md` link to
  `stacks/` and `docs/tooling.md`, which new projects do not have.

## 4. Structure

One rule: **the root belongs to the tool repo, `stacks/` belongs to new projects, and
`stacks/template.toml` names the root files that belong to both.**

```text
template-repository/
│
│   SHARED: used here and in every new project
├── AGENTS.md, CLAUDE.md, .github/copilot-instructions.md, LICENSE
├── .agents/README.md
├── .claude/skills                      link to ../.agents/skills
├── .vscode/settings.json
├── .mise/conf.d/00-shared.toml         python version, template address, default task
├── .mise/tasks/                        clean, gcpr, release, update-template, work, README
├── docs/principles/
├── work/README.md, work/*/README.md
│
│   STACK: inactive here, copied into new projects
├── stacks/
│   ├── template.toml                   lists what goes where, see section 6
│   ├── common/                         every new project gets this
│   │   ├── README.md, .todo, docs/README.md   short starters
│   │   ├── .gitignore, .gitattributes  rules every project needs
│   │   └── .mise/                      empty config.toml, doctor.py, local example
│   ├── go/, elixir/, astro/            tools, tasks, skill, linters, Claude settings,
│   │                                   .gitignore, .gitattributes
│   └── phoenix/                        added on top of elixir
│
│   TOOL: only here, removed from new projects
├── README.md, .todo
├── .gitignore, .gitattributes, .claude/settings.json
├── .mise/config.toml                   init, template-check, outdated-stacks, all
├── .mise/template/                     init.py, update.py, manifest.py, checks, tests
├── stacks/README.md
├── docs/README.md, docs/tooling.md
└── work/studies/multi/ and other records
```

A new Phoenix project after setup:

```text
my-project/
├── AGENTS.md, CLAUDE.md, LICENSE, .github/, .vscode/, work/   shared
├── docs/principles/                                    shared, yours from now on
├── .agents/skills/elixir/, .agents/skills/phoenix/     from the stacks
├── .claude/settings.json                               from elixir
├── .mise/conf.d/00-shared.toml                         shared
├── .mise/conf.d/elixir.toml, phoenix.toml              from the stacks
├── .mise/config.toml                                   yours, starts empty
├── .mise/template.toml                                 what updates and what does not
├── .gitignore, .gitattributes                          common + elixir + phoenix
└── README.md, .todo, docs/README.md                    starters, yours from now on
```

### Why the shared files stay in the root

The tool repo uses them itself. One copy means an improvement made here is immediately
real, tested by daily use, and ready for the next update.

| Option | Result |
| --- | --- |
| **Shared files in root, listed by name** | One copy. Needs a list. **Chosen.** |
| Everything for new projects in a `template/` folder | Clean split, but `AGENTS.md` and `work/` exist twice and drift apart. |
| Same, with links instead of copies | Links in Git are unreliable on Windows. |
| Two repositories | Already tried with a separate tasks repository and reverted in `aaa7827`. |

### Safe by default

A root file that is not listed in `stacks/template.toml` is removed from new projects.
Forgetting to list a file therefore gives a missing file, which is noticed. It never leaks a
tool file. For stack folders the check is strict: every file must be listed.

## 5. Setup: `mise run init <stack>`

```text
mise run init go
mise run init phoenix       # includes elixir
```

The name is `init` because `setup` already means "install project dependencies" in the
stacks.

Steps:

1. Check safety (below). Stop before any change if a check fails.
2. Read the files listed for `common` and the chosen stacks into memory.
3. Delete every Git-tracked file that is not shared. Untracked files are never touched, except
   the Python cache in `.mise/template/`, which would otherwise keep that folder alive.
4. Write the stack files. `.gitignore` and `.gitattributes` are joined from all layers. Any
   other file provided twice is an error.
5. Put the folder name into `README.md` as the project title.
6. Write `.mise/template.toml`.
7. Print the next steps. Nothing is committed.

The task removes itself, because its script and its definition are tool files. This works:
Python has already loaded the script ([experiment 4](evidence/experiments.md#4-prototype-of-init)).

### The dangerous case

A new project looks exactly like the tool repo until `init` has run. Running `init` here by
mistake would delete most of this repository. Two checks prevent damage:

- `init` stops when Git remote `origin` is the template address (`TEMPLATE_REPO`), in SSH or
  HTTPS form.
- `init` stops when there are uncommitted changes. Everything it deletes can be restored
  from Git.

The current check (`stacks/` and `.mise/template/` exist) cannot be used here. It is true in
both places.

## 6. Update: `mise run update-template`

### The file that controls it

`.mise/template.toml` is created by `init`, committed with the project, and lists every file
that came from the template. Example for a Go project, shortened:

```toml
# Files this project got from the template.
# update: replaced by `mise run update-template`.
# keep:   never touched. Move a line here to stop its updates.

[shared]
update = [
  ".mise/conf.d/00-shared.toml",
  "AGENTS.md",
  "work/README.md",
]
keep = [
  ".vscode/settings.json",
  "LICENSE",
  "docs/principles/README.md",
]

[common]
update = []
keep = [
  ".gitignore",
  "README.md",
]

[go]
update = [
  ".agents/skills/go/SKILL.md",
  ".golangci.yml",
  ".mise/conf.d/go.toml",
  ".mise/tasks/test.py",
]
keep = [
  ".go-arch-lint.yml",
  ".gitignore",
]
```

The tool repo has the same file in the same format as `stacks/template.toml`, with a section
for every stack. It holds the defaults for new projects. `init` copies the matching sections.

- **Every file is named.** No patterns. What you read is what happens.
- **The project's file decides.** Move `.golangci.yml` to `keep`, and it stays yours.
- **The sections name the stacks.** No other record of the chosen stack is needed.
- mise does not load `.mise/template.toml` as configuration (tested).

### Rules

| Situation | What `update-template` does |
| --- | --- |
| Listed under `update` | Replaces the file |
| Listed under `keep` | Nothing |
| New `update` file in the template, project has no such file | Adds the file and lists it under `update` |
| New `update` file in the template, project already has its own | Leaves it, lists it under `keep`, reports it |
| New `keep` file in the template | Nothing. These files are only for new projects. |
| Listed under `update`, but no longer part of the template | Leaves it and reports it until you remove the line |

The task rewrites `.mise/template.toml` only when it adds a line. Comments you add there are
then lost.

### Defaults

| Default | Files |
| --- | --- |
| `update` | `AGENTS.md`, `CLAUDE.md`, Copilot instructions, `.agents/README.md`, `work/` guides, `.mise/conf.d/00-shared.toml`, `.mise/conf.d/<stack>.toml`, common and stack tasks, stack skills, `.golangci.yml`, `biome.json` |
| `keep` | `README.md`, `LICENSE`, `.todo`, `docs/`, `.gitignore`, `.gitattributes`, `.mise/config.toml`, `doctor.py`, `.claude/`, `.vscode/settings.json`, `.go-arch-lint.yml` |

### Other decisions

- **Project settings go into project files.** `.mise/config.toml` wins over
  `.mise/conf.d/*.toml` for tools, variables, and tasks
  ([experiment 2](evidence/experiments.md#2-which-mise-file-wins)). To pin another Go version
  or change `all`, define it there.
- **The logic stays in the tool repo.** The project gets a script of about 30 lines. It
  clones the template and runs the `update.py` found in the clone. Today a new project would
  get a 361-line script that knows only the rules from the day it was copied.
- **No options.** The task requires a clean Git state. Review with `git diff`, undo with
  `git restore <path>`. `update-work`, `update-skills`, and the four options go away.

Accepted manual cleanup: `work/issues/README.md` and `work/backlog/README.md` lose the
project's own lists on every update. Restore them with `git restore`, or move the two lines
to `keep`.

## 7. `.gitignore` and `.gitattributes`

Each stack gets its own part. `stacks/common` holds what every project needs, and `init`
joins the parts. Without joining, `phoenix` would replace the `elixir` file, and every stack
would repeat the common rules.

| Part | `.gitignore` | `.gitattributes` |
| --- | --- | --- |
| `common` | mise local config, Python cache, `.test-results/`, `.cache/`, `bin/`, `.env*` | `* text=auto eol=lf`, binary files, Markdown as documentation |
| `go` | `.gocache/` | `vendor/`, generated Go files |
| `elixir` | `_build/`, `deps/`, `/cover/`, crash dumps, `*.ez`, `*.plt` | readable Elixir diffs |
| `phoenix` | built assets | none |
| `astro` | `node_modules/`, `dist/`, `.astro/` | bundled JavaScript files |

- **`.env` must go to `common`.** Today it sits in the Node section. A plain split would leave
  Go and Elixir projects without protection against committing secrets.
- **`eol=lf` solves the line-ending problem**, here and in new projects. Three existing
  projects already do this.
- Rules for Rust, D2, manual pages, and `captures/` are dropped. No stack uses them. Attribute
  rules for folders that Git ignores, such as `node_modules/`, have no effect and are dropped
  too.
- These files are active inside `stacks/<name>/` in the tool repo too. Tested: they hide no
  stack file. `template-check` should verify this from now on.

## 8. Principles

Every new project starts with a copy of `docs/principles/`. All its files are listed under
`keep`, so they belong to the project from then on and can be changed freely.

References to `docs/principles` in `AGENTS.md` and `work/` stay valid without changes. A
principle added here later reaches old projects only by hand.

## 9. `AGENTS.md`

Overwriting it is safe if project rules live elsewhere. The existing projects show this works
([experiment 6](evidence/experiments.md#6-existing-projects)):

- Three of five projects have an `AGENTS.md` that differs from the template by 3 to 17 lines.
  The differences are older template wording and one small rewording. None is a real project
  rule.
- One of them already keeps its rules in a project skill, and its file differs least.
- The two others wrote their own rules directly into `AGENTS.md`. Those are the files an
  overwrite would damage.

Project rules belong into a skill, for example `.agents/skills/project/SKILL.md`. `AGENTS.md`
already says that project conventions live in skills. It needs no change and must not mention
the template: daily work in a project does not involve the template at all.

## 10. Checks

`template-check` gains one test that matters most: **build a new project for each stack in a
temporary folder and inspect it.** For `go`, `elixir`, `phoenix`, and `astro` it verifies:

- no dead links and no mention of `stacks/`;
- no tool file present, all shared and stack files present;
- valid TOML and JSON, tasks executable, `.claude/skills` link intact;
- `.mise/template.toml` lists exactly the files that came from the template.

A second check keeps `stacks/template.toml` complete: every file in a stack folder is listed
exactly once, and every listed file exists.

The prototype found 7 dead links per stack this way. The current rule against a README in a
stack folder needs an exception for `stacks/common`.

Update tests use two temporary Git repositories, as the current tests do.

## 11. Check Against the Principles

- **Experimentation**: the old layout and old commands are not kept alive. No new tool and no
  version tracking. Existing projects are not migrated.
- **Configuration is documentation**: what an update changes is written in one reviewable file
  per project. The defaults for all stacks are in one file here.
- **Evidence before assumption**: `init` was prototyped for all stacks, `update-template` for a
  Go and an Elixir project. What was not tested is listed below.

## 12. Not Verified

- GitHub's "Use this template" keeps the `.claude/skills` link and executable task files.
- Behavior on native Windows, including a task script deleting or replacing itself.
- `mise run all` in a real project for `elixir`, `phoenix`, and `astro` (already in `.todo`).

## 13. Out of Scope

- Generating application code such as `go.mod` or `mix.exs`. Use `go mod init`, `mix phx.new`,
  or `pnpm create astro` after `init`.
- Updating principles in existing projects.
- Moving the existing projects to the new layout.
- Combining two language stacks in one project.
