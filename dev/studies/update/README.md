# Template Update Study

Study of how derived projects created from this template repository can pull the latest
`dev/` folder conventions and agent skills from the template repository's `main` branch
using simple `mise` tasks.

Related files:

- [summary.md](summary.md): concise findings and recommendation.
- [open-questions.md](open-questions.md): unresolved decisions with context and recommendations.
- [plan.md](plan.md): high-level path from decisions to implementation.
- [evidence/repo-inventory.md](evidence/repo-inventory.md): point-in-time factual baseline (commit `1eb2b40`).

## 1. Objective and Constraints

Requirements from the request:

1. After creating a project from this template repository, allow updating the `dev/`
   folder and agent skills when they improve in the template repository.
2. No versioning or lockfile machinery: always use the latest `main` branch.
3. Implement via `mise` tasks that replace local files with the latest versions from
   the template repository.

Repository constraints (see [evidence/repo-inventory.md](evidence/repo-inventory.md)):

- Task scripts live locally in `.mise/`, use Python 3.15 standard library only, and must
  work on Windows, Linux, and macOS.
- `git` is already a required tool; avoid adding new external tools (`gh`, Copier, Cruft).
- Must keep `mise run all` (`template-check` + unit tests) green and deterministic without
  network calls in automated tests.

## 2. Key Findings From Repository Inspection

Inspecting the actual repository layout revealed three traps that a naive "copy folder
from `main`" implementation would hit immediately.

### Finding 1: `dev/` Cannot Be Replaced as a Whole Directory

In a derived project, `dev/` holds the project's own plans, studies, issues, backlog
items, and custom principles. Meanwhile, the template repository also uses `dev/` for
its own working records (for example, `dev/studies/update/`).

Replacing `dev/` recursively would:

- delete the derived project's own plans, studies, issues, backlog items, and custom
  principles; and
- copy the template repository's own studies, plans, issues, and backlog items into
  every derived project.

Even among the template blueprint files, three README files currently mix template
conventions with project-specific lists (see [evidence/repo-inventory.md](evidence/repo-inventory.md)):

```text
dev/
+-- README.md                    [pure blueprint -> safe to overwrite]
+-- plans/
|   +-- README.md                [pure blueprint -> safe to overwrite]
|   +-- <project plans>/         [project data   -> NEVER touch]
+-- studies/
|   +-- README.md                [pure blueprint -> safe to overwrite]
|   +-- <project studies>/       [project data   -> NEVER touch]
+-- backlog/
|   +-- README.md                [MIXED: guide + Top 5 / Index tables]
|   +-- <project items>.md       [project data   -> NEVER touch]
+-- issues/
|   +-- README.md                [MIXED: guide + Open issues list]
|   +-- <project issues>.md      [project data   -> NEVER touch]
+-- principles/
    +-- README.md                [MIXED: guide + principles table]
    +-- configuration.md         [template principle -> overwrite]
    +-- evidence.md              [template principle -> overwrite]
    +-- experimentation.md       [template principle -> overwrite]
    +-- <project principle>.md   [project data   -> NEVER touch]
```

Notably, `.mise/tasks/dev.py` already scans all five categories dynamically from disk
and frontmatter, and `dev/plans/README.md` and `dev/studies/README.md` already omit
manual indexes.

### Finding 2: Agent Skills Live at Different Paths in Template vs Derived Projects

In the template repository, `.agents/skills/` contains only `.gitkeep`. Active language
and framework skills live inside `stacks/`:

```text
Template repository                          Derived project
----------------------------------------     -----------------------------------
.agents/skills/<shared>/                ---> .agents/skills/<shared>/
stacks/go/.agents/skills/go/            ---> .agents/skills/go/
stacks/elixir/.agents/skills/elixir/    ---> .agents/skills/elixir/
stacks/phoenix/.agents/skills/phoenix/  ---> .agents/skills/phoenix/
stacks/astro/.agents/skills/astro/      ---> .agents/skills/astro/
(not in template)                            .agents/skills/<custom>/ [preserve]
```

Consequences:

- Copying `.agents/skills/` directly from the template root would miss every stack skill
  (`go`, `elixir`, `phoenix`, `astro`).
- Derived projects delete `stacks/` during setup, so the updater must map local skill
  names in `.agents/skills/<name>/` against both template root `.agents/skills/<name>/`
  and `stacks/*/.agents/skills/<name>/`.
- Derived projects can add custom skills under `.agents/skills/<custom>/`, which must be
  preserved.
- `.agents/README.md` contains a project-customized Active Skills table and template
  references to `stacks/`, so it should not be blindly overwritten.
- `.claude/skills` is a symlink to `../.agents/skills`, so replacing subdirectories inside
  `.agents/skills/` automatically updates Claude Code without touching the symlink.
- `AGENTS.md` states: "When you are corrected on a convention, propose the correction for
  the matching skill." Direct edits to a template skill in a derived project will be
  overwritten on update, so Git diff review and a clear convention (upstream general rules,
  put project-specific rules in a separate skill) are essential.

### Finding 3: The Template Repo Is Tiny (~118 KB), Making Shallow Git Clone Ideal

Measured working tree size is 55 files / 120,654 bytes (~118 KB); the entire `.git`
directory is ~972 KB. There is no performance need for sparse checkout, partial clone
filters, GitHub API pagination, or caching layers.

## 3. Options Analysis

### 3.1 Fetching Latest `main`

| Option | Auth (private repos) | Cross-platform | Path remapping | Local offline tests | Verdict |
| --- | --- | --- | --- | --- | --- |
| A. Temp shallow `git clone` | Works (SSH + HTTPS creds) | Yes (handle Win RO `.git`) | Easy in Python | Easy (temp local git repo) | **Recommended** |
| B. GitHub tarball via `urllib` | Fails without token/auth | SSL/proxy quirks on Win | Easy in Python | Needs HTTP mock/server | Rejected |
| C. `git archive --remote` | N/A | N/A | N/A | N/A | **Unsupported on GitHub** |
| D. Persistent `template` git remote | Works | Yes | Still needs Python copy | Mutates `.git/config` | Rejected |
| E. GitHub CLI (`gh api`) | Works if `gh` authed | Adds `gh` dependency | Easy in Python | Needs mock | Rejected |
| F. Copier / Cruft / Submodules | Works | Adds tool + version state | Complex | Heavy | Rejected (violates KISS / no-versioning) |

Why Option A (`git clone --depth 1 --branch main --single-branch`) wins:

- Reuses the developer's existing Git SSH keys or HTTPS credential manager, so it works
  for both public and private repos, forks, and non-GitHub remotes.
- Leaves zero persistent state in `.git/config` or the project's object store.
- Trivial to test deterministically offline by cloning a temporary local Git repo in
  `unittest`.
- With `-c core.symlinks=false`, avoids Windows symlink privilege issues on `.claude/skills`
  inside the temporary clone.
- Note on Windows cleanup: `.git/objects/` files are read-only on Windows; cleanup must
  pass an `onexc` handler to `shutil.rmtree` that clears the read-only attribute before
  retrying deletion.

### 3.2 Replacing Files in `dev/`

Rule-based blueprint selection (evaluated dynamically on the cloned template `dev/`):

1. Copy `dev/README.md`.
2. For each immediate subdirectory `<cat>` in template `dev/` that has `<cat>/README.md`,
   copy `dev/<cat>/README.md`.
3. For each top-level `*.md` file in template `dev/principles/`, copy it to local
   `dev/principles/`.
4. Never copy subdirectories or non-README item files from `plans/`, `studies/`,
   `issues/`, or `backlog/`. Never delete extra local files in `dev/`.

This automatically picks up newly added template principles and any future `dev/`
category without updating the script in derived projects, while never leaking the
template repository's own studies or plans.

Handling the 3 mixed README files (`backlog/README.md`, `issues/README.md`,
`principles/README.md`):

- **Option 1 (Recommended)**: Decouple conventions from project indexes in the template
  repository.
  - Remove `## Open issues` from `dev/issues/README.md` (use `mise run dev --detailed`).
  - Remove `## Index` from `dev/backlog/README.md` (use `mise run dev --detailed`; if
    manual top-5 priority notes are needed, keep them in a separate project-owned file
    like `dev/backlog/priorities.md`).
  - For `dev/principles/README.md`, either drop the manual principle table (rely on
    `mise run dev --detailed`) or treat it as template-owned and keep custom project
    principles listed only via `dev.py`.
  - Result: 100% clean overwrite with zero merge friction and zero magic markers.
- **Option 2 (Fallback)**: Keep current files unchanged, overwrite them on update, and
  rely on `git diff` / `git checkout -p` to restore project index lines. Zero upfront
  change, but repeats manual conflict recovery on every `update-dev` run.
- **Option 3 (Rejected)**: Split files using HTML marker comments (for example
  `<!-- project-specific -->`) and splice halves. Fragile, implicit, and hides format
  rules inside comments.

### 3.3 Replacing Agent Skills

Build a skill catalog from the cloned template repository:

- Shared skills: `<template>/.agents/skills/<name>/` (containing `SKILL.md`).
- Stack skills: `<template>/stacks/<stack>/.agents/skills/<name>/` (containing `SKILL.md`).
- Fail fast if two template sources define the same skill name (also validate in
  `.mise/template/check.py`).

How to decide which skills to update in a derived project:

- **Option A (Recommended): Local auto-discovery + explicit CLI override**
  - With no skill arguments:
    - For every local skill directory `.agents/skills/<name>/`: if `<name>` exists in the
      template catalog (shared or stack), replace the entire `.agents/skills/<name>/`
      directory with the template version. Otherwise leave untouched and report as
      `preserved (project-specific)`.
    - For every shared skill in template root `.agents/skills/<name>/`: install or update
      it locally (none exist today; future universal skills arrive automatically).
  - With explicit skill arguments (for example `mise run update-skills phoenix`):
    - Install or replace only the named skill(s) from the template catalog. Fail fast and
      list available skills if a name is unknown.
  - Zero extra config to maintain or drift out of sync with `.agents/skills/`.
- **Option B: Explicit stack list in a config file (for example `stacks = ["elixir", "phoenix"]`)**
  - Extra config to maintain manually during project setup. Only pays off if updates
    later expand to stack tool configs (`.mise/conf.d/*.toml`, `.golangci.yml`,
    `biome.json`), which is out of scope right now.

Why replacing the entire matched skill folder `.agents/skills/<name>/` is better than
copying only `SKILL.md`:

- A skill may later include helper scripts or reference files alongside `SKILL.md`.
- Replacing the whole matched skill folder cleanly propagates file additions, edits, AND
  deletions inside that skill, while leaving sibling custom skill folders untouched.

### 3.4 `mise` Task Structure and Configuration

| Option | User commands | Implementation layout | Pros / Cons |
| --- | --- | --- | --- |
| A. One file task + inline shortcuts | `mise run update-template`, `mise run update-dev`, `mise run update-skills` | `.mise/tasks/update-template.py` + `[tasks.update-dev]` and `[tasks.update-skills]` in `.mise/config.toml` | **Recommended**: clear task names in `mise tasks ls`, single script to test/maintain, single `git clone` when updating both |
| B. Single file task only | `mise run update-template [dev\|skills]` | `.mise/tasks/update-template.py` | Simplest config, less discoverable in `mise tasks ls` |
| C. Two separate file tasks | `mise run update-dev`, `mise run update-skills` | `.mise/tasks/update-dev.py`, `.mise/tasks/update-skills.py` | Two clones when running both, duplicated fetch/safety code (note: `.mise/template/check.py` requires every `.py` directly in `.mise/tasks/` to be an executable task, so shared helpers cannot sit beside them) |

Configuration in `.mise/config.toml` `[env]`:

```toml
[env]
# Upstream template repository and branch used by update-* tasks.
# Override locally in .mise/config.local.toml (for example to switch HTTPS/SSH).
TEMPLATE_REPO = "https://github.com/miroslav-matejovsky/template-repository.git"
TEMPLATE_BRANCH = "main"
```

CLI flags override env defaults (`--repo`, `--branch`, `--dry-run`, `--force`).

### 3.5 Safety and Observability

1. **Self-protection**: Detect if running inside the template repository itself (for
   example, both `stacks/` and `.mise/template/` exist) and abort with a clear error so
   template maintenance work is never overwritten by older `origin/main`.
2. **Clean target check**: Before modifying any file, run `git status --porcelain` on
   target paths (`dev` and/or `.agents/skills`) and abort if uncommitted edits exist
   (bypassable with `--force`). Git remains a reliable undo mechanism (`git diff`,
   `git restore`).
3. **Preview mode**: `--dry-run` clones `main`, computes the exact plan, prints every
   planned action (`add`, `update`, `unchanged`, `preserve`), and exits without modifying
   the working tree.
4. **Observable output**: Every run prints:
   - effective repo URL, branch, and fetched short commit SHA;
   - per-file / per-skill status (`added`, `updated`, `unchanged`, `preserved`); and
   - reminder to inspect `git diff`.

## 4. Evaluation Against `dev/principles/`

### Experimentation (`dev/principles/experimentation.md`)

- **Passes**: Minimizes commitments. Uses one small Python stdlib script (~150-200 lines),
  no version lockfiles, no third-party sync framework, no persistent Git remotes, and no
  new config file format. Easy to change or discard once tested in real projects.

### Configuration Is Documentation (`dev/principles/configuration.md`)

- **Passes**:
  - Operationally meaningful values (`TEMPLATE_REPO`, `TEMPLATE_BRANCH`) are declared in
    `.mise/config.toml` with comments and sensible defaults, overridable per machine via
    `.mise/config.local.toml` or per run via CLI flags.
  - Stable discovery mechanics (`dev/` blueprint rules, `stacks/*/.agents/skills/*` lookup)
    stay in code rather than becoming noisy configuration.
  - Inputs and preconditions are validated before modifying files.
  - Effective config and resolved commit SHA are printed on every run.

### Evidence Before Assumption (`dev/principles/evidence.md`)

- **Passes**:
  - Decisions rely on measured repo size (~118 KB), verified file inventories, verified
    `check.py` / `dev.py` / `gcpr.py` / `release.py` behaviors, and observed git history
    (`cf6657c` -> `aaa7827` -> `1eb2b40`).
  - Unverified assumptions (public vs private visibility, SSH vs HTTPS preference, scope
    of `AGENTS.md` and mixed `dev/` README files) are separated into `open-questions.md`
    instead of silently assumed.

## 5. Recommended End-to-End Flow

```text
mise run update-template [--dry-run] [--force] [--repo URL] [--branch NAME]
  (or: mise run update-dev / mise run update-skills [SKILL ...])
        |
        v
1. Validate environment & safety
   - Abort if running inside template repo (stacks/ + .mise/template/ exist)
   - Abort if target paths have uncommitted git changes (unless --force)
   - Resolve effective TEMPLATE_REPO and TEMPLATE_BRANCH (CLI > env > default)
        |
        v
2. Fetch latest template snapshot
   - Create TemporaryDirectory (with Windows read-only cleanup handler)
   - git clone --depth 1 --branch <branch> --single-branch -c core.symlinks=false
   - Read short commit SHA via git -C <tmp> rev-parse --short HEAD
        |
        v
3. Compute update plan
   - dev target:
       dev/README.md
       dev/<cat>/README.md (for each category dir in template dev/)
       dev/principles/*.md (top-level template principle files)
   - skills target:
       index template .agents/skills/<name>/ and stacks/*/.agents/skills/<name>/
       select requested skills OR (local matching skills + template shared skills)
       mark unmatched local skills as preserved
        |
        v
4. Apply (unless --dry-run) & print summary
   - Print source repo, branch, commit SHA
   - Copy/replace files (replace whole matched skill directory; never touch project data)
   - Print per-item status (added / updated / unchanged / preserved)
   - Remind user to review with `git diff`
```

## 6. Verification Strategy (When Implementing)

Per `AGENTS.md` testing rules (TDD, deterministic, offline):

- Create unit tests in `.mise/template/test_template.py` using `tempfile.TemporaryDirectory`
  to initialize a local Git repository representing the template repo (with a `main`
  branch, `dev/` blueprints + a template study, and `stacks/*/.agents/skills/*`) and a
  second local Git repository representing a derived project.
- Verify offline:
  - `update-dev` updates blueprint files and adds new template principles while preserving
    derived-project plans, studies, issues, backlog items, and custom principles, and never
    copying template-repo studies/plans.
  - `update-skills` updates matching installed stack skills, installs template shared
    skills, supports explicit skill arguments, replaces deleted files inside a matched
    skill, preserves project-specific skills, and fails on unknown skill names.
  - Guardrails fail fast on dirty target paths (unless `--force`), inside the template repo
    itself, and on duplicate skill names.
  - `--dry-run` reports planned changes without modifying any file.
- Record live verification against a real GitHub clone and Windows cleanup check in
  `.todo` (do not run live external verification during automated test runs).
