# Open Questions

Review and answer these questions before writing the implementation plan.
Each question includes factual context from this repository, why the answer matters,
and a recommended default.

## 1. How should the 3 mixed `dev/` README files be handled?

**Question**: Should we remove project-specific index sections from
`dev/backlog/README.md`, `dev/issues/README.md`, and `dev/principles/README.md` before
adding `update-dev`, or overwrite them as-is and let Git diff handle recovery?

**Context**:
- `dev/README.md`, `dev/plans/README.md`, and `dev/studies/README.md` contain only
  conventions and have no project-specific lists.
- `dev/backlog/README.md` has `## Top five next-work items` and `## Index` tables.
- `dev/issues/README.md` has `## Open issues`.
- `dev/principles/README.md` has a table of principles (where a project may add its own).
- `.mise/tasks/dev.py` already scans all five categories and lists items with frontmatter
  via `mise run dev --detailed`.

**Why it matters**:
If those files remain mixed, every `update-dev` run will wipe the derived project's
backlog tables, open issues list, and custom principle rows, forcing manual restoration
via `git checkout -p`.

**Recommendation**:
Decouple conventions from project lists in the template repository:
- Drop `## Open issues` from `dev/issues/README.md` (use `mise run dev --detailed`).
- Drop `## Index` from `dev/backlog/README.md` (use `mise run dev --detailed`, and if a
  manual top-5 priority note is still wanted, put it in a separate project-owned file such
  as `dev/backlog/priorities.md`).
- Drop the manual table from `dev/principles/README.md` (or state that it lists only
  shared principles and `mise run dev --detailed` lists all principles).
That makes every `dev/*/README.md` 100% template-owned and safely replaceable.

## 2. Should scope stay strictly `dev/` and agent skills, or include `AGENTS.md` / `dev.py`?

**Question**: Should updates cover only `dev/` blueprints and `.agents/skills/`, or should
we also support updating `AGENTS.md` and/or `.mise/tasks/dev.py`?

**Context**:
- The request names `dev/` and agent skills.
- `AGENTS.md` defines the core rules that every skill extends.
- `.mise/tasks/dev.py` parses `dev/` categories and frontmatter, so a change in `dev/`
  conventions can require a matching change in `dev.py`.
- Derived projects may customize `AGENTS.md` for project-specific rules.

**Why it matters**:
Expanding scope increases the chance of overwriting project-specific customizations
(especially in `AGENTS.md`), while excluding `dev.py` means `dev/` format changes and
`dev.py` parser updates can drift apart.

**Recommendation**:
Keep initial scope strictly to `dev/` and `.agents/skills/` (YAGNI). Structure the script
around named targets so adding an optional `agents` or `dev-task` target later is trivial
if drift becomes a real pain point.

## 3. Which `mise` task interface do you prefer?

**Question**: Do you want separate task names (`update-dev`, `update-skills`,
`update-template`) or a single task with subcommands (`update-template dev`,
`update-template skills`)?

**Context**:
- Existing tasks are short verbs/nouns in `.mise/tasks/` (`clean`, `dev`, `doctor`,
  `gcpr`, `release`).
- Inline tasks in `.mise/config.toml` can wrap one shared script with `raw = true` so
  flags like `--dry-run` still work.

**Why it matters**:
Determines what shows up in `mise tasks ls`, how developers invoke updates, and how the
script is structured under `.mise/`.

**Recommendation**:
Use one Python script `.mise/tasks/update-template.py` (handles `dev`, `skills`, or both
in a single `git clone`) plus two inline shortcuts in `.mise/config.toml`:
- `mise run update-dev`
- `mise run update-skills`
- `mise run update-template` (runs both in one clone)

## 4. Should `update-skills` auto-install new shared skills from template root?

**Question**: When running `mise run update-skills` with no arguments, should it:
(a) update matching installed skills AND install any shared skills found in template root
`.agents/skills/`, or
(b) update ONLY skills that already exist locally in `.agents/skills/`?

**Context**:
- Today, template root `.agents/skills/` has only `.gitkeep`; all 4 current skills (`go`,
  `elixir`, `phoenix`, `astro`) live under `stacks/<stack>/.agents/skills/<name>/`.
- Stack skills should never be auto-installed into projects that do not use that stack
  (a Go project should not receive Elixir/Astro skills).
- If the template repo later adds a universal skill in root `.agents/skills/` (for
  example, a study-writing skill), auto-installing root skills delivers it automatically.

**Why it matters**:
Defines whether derived projects get future universal skills automatically or only opt-in
by passing explicit skill names (`mise run update-skills <name>`).

**Recommendation**:
Option (a): match locally installed skills against both root and `stacks/` (preserving any
project-specific skills not in the template), auto-install root shared skills, and allow
passing explicit skill names (`mise run update-skills phoenix`) to install/update specific
stack skills on demand.

## 5. Is the template repository public or private, and should default URL be HTTPS or SSH?

**Question**: Should the default `TEMPLATE_REPO` in `.mise/config.toml` use HTTPS
(`https://github.com/miroslav-matejovsky/template-repository.git`) or SSH
(`git@github.com:miroslav-matejovsky/template-repository.git`)?

**Context**:
- The local `origin` remote in this repository is SSH
  (`git@github.com:miroslav-matejovsky/template-repository.git`).
- Repository visibility (public vs private) was not verified against GitHub.
- HTTPS works with zero auth on public repos and with Git Credential Manager on private
  repos, while SSH requires SSH keys on every machine (including Windows).

**Why it matters**:
Controls whether `mise run update-template` works out of the box on every machine without
local overrides.

**Recommendation**:
Use HTTPS as the default if the repository is public (and document `.mise/config.local.toml`
to override with SSH or a fork URL). Use SSH as default only if the repository is private
and all machines already use SSH keys.

## 6. Clean working tree check: target paths only, or entire repository?

**Question**: Should update tasks abort if there are uncommitted changes anywhere in the
repository, or only if there are uncommitted changes inside the target paths (`dev/` or
`.agents/skills/`)?

**Context**:
- `.mise/tasks/gcpr.py` and `.mise/tasks/release.py` require the entire working tree to
  be clean (`git status --porcelain`).
- Requiring clean target paths protects every file that could be overwritten while still
  allowing updates while code changes are in progress in `src/`.
- Requiring a clean entire repo ensures `git diff` shows only the template update.

**Why it matters**:
Affects daily workflow convenience versus how clean `git diff` is after an update.

**Recommendation**:
Check target paths only (`git status --porcelain -- dev` and/or `-- .agents/skills`) and
provide `--force` to override and `--dry-run` to preview.

## 7. How should local edits to template skills or principles be handled?

**Question**: Are you comfortable with direct replacement overwriting any local edits made
to template skills (such as `.agents/skills/go/SKILL.md`) and relying on `git diff` review?

**Context**:
- `AGENTS.md` says: "When you are corrected on a convention, propose the correction for
  the matching skill."
- In a derived project, an agent following that rule will edit `.agents/skills/go/SKILL.md`
  directly unless told to place project-only rules in a separate skill.
- Running `update-skills` will overwrite those local edits (visible in `git diff`).

**Why it matters**:
Without a clear convention, local convention tweaks added by agents could be silently lost
on the next skill update if the user commits without checking `git diff`.

**Recommendation**:
Keep replacement simple (no 3-way merge) and document the rule in `.agents/README.md` and
`docs/tooling.md`:
- Upstream general language/framework rules to the template repository.
- Put project-specific conventions in a separate project skill (for example
  `.agents/skills/project/SKILL.md`) or a separate principle file under `dev/principles/`.
- Always review `git diff` after running an update task.

## 8. Is leaving retired template principles for manual deletion acceptable?

**Question**: If the template repository ever deletes or renames a file in
`dev/principles/`, is it acceptable that derived projects keep the old file until removed
manually?

**Context**:
- Inside a matched skill directory (`.agents/skills/<name>/`), replacing the whole folder
  removes deleted files cleanly.
- Inside `dev/principles/`, template principles and project-specific principles live side
  by side. Without a manifest/lockfile tracking template-owned filenames, the script
  cannot distinguish a deleted template principle from a custom project principle.

**Why it matters**:
Avoids introducing a manifest/state file, which would re-introduce the versioning/tracking
complexity the request explicitly wants to avoid.

**Recommendation**:
Accept manual removal for retired template principles and do not add a manifest file.
Keep full-directory replacement for matched skill directories.
