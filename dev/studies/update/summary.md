# Summary: Template Update Study

## Goal

Let projects created from this template repository pull the latest `dev/` conventions
and agent skills from the template repository's `main` branch using simple `mise` tasks,
without versioning or merge machinery.

## Key Findings

1. **Do not replace `dev/` recursively.** Derived projects store their own plans, studies,
   issues, backlog items, and custom principles in `dev/`, while the template repository
   also stores its own studies/plans there (such as `dev/studies/update/`). Updates must
   target only template-owned blueprint files (`dev/README.md`, `dev/*/README.md`,
   `dev/principles/*.md`).
2. **Three `dev/` README files currently mix guides and project lists.**
   `dev/backlog/README.md`, `dev/issues/README.md`, and `dev/principles/README.md` include
   project-editable index tables/sections alongside convention text. Overwriting them
   clobbers those sections unless conventions and project indexes are decoupled (note that
   `mise run dev --detailed` already generates item listings dynamically).
3. **Agent skills live in different paths in template vs derived repos.**
   Template language/framework skills live in `stacks/<stack>/.agents/skills/<name>/`,
   while derived projects delete `stacks/` and keep active skills in
   `.agents/skills/<name>/` alongside project-specific custom skills. `.agents/README.md`
   is project-customized and should not be blindly replaced.
4. **The template repository is tiny (~118 KB working tree).** A temporary shallow
   `git clone --depth 1 --branch main --single-branch` is fast, cross-platform, works for
   public and private repos using existing Git credentials, needs no new tools, and can be
   unit-tested offline with temporary local Git repositories.

## Recommended Design

- **Tasks**: One Python stdlib script `.mise/tasks/update-template.py` with inline
  shortcuts `[tasks.update-dev]` and `[tasks.update-skills]` in `.mise/config.toml`
  (plus `mise run update-template` to run both in a single clone).
- **Config**: `TEMPLATE_REPO` and `TEMPLATE_BRANCH = "main"` in `.mise/config.toml`
  `[env]`, overridable in `.mise/config.local.toml` or via `--repo` / `--branch`.
- **dev updates**: Replace `dev/README.md`, `dev/<category>/README.md`, and template
  `dev/principles/*.md`; never touch project working records or custom principles.
  Ideally decouple the 3 mixed `dev/` README files first so overwrites are conflict-free.
- **Skill updates**: Auto-discover installed `.agents/skills/<name>/` and replace any
  directory matching a template skill (from root `.agents/skills/` or
  `stacks/*/.agents/skills/`). Preserve unmatched custom skills. Allow explicit skill
  names (`mise run update-skills phoenix`) to pull in a skill on demand.
- **Safety**: Refuse to run inside the template repo itself, check for uncommitted edits
  in target paths (unless `--force`), support `--dry-run`, and print the resolved source
  commit SHA plus a per-file summary so the user can review changes with `git diff`.

## Decisions Needed Before Implementing

See [open-questions.md](open-questions.md) for details and recommendations on:

1. Decoupling vs overwriting the 3 mixed `dev/` README files.
2. Keeping scope to `dev/` + skills vs also covering `AGENTS.md` or `.mise/tasks/dev.py`.
3. Preferred `mise` task names (`update-dev` / `update-skills` / `update-template` vs
   single task).
4. Auto-discovery + shared skill installation rules for `.agents/skills/`.
5. Public vs private template repo visibility (HTTPS vs SSH default URL).
6. Clean working tree check: target paths only vs entire repository.
7. Workflow rule for local edits to template skills (`AGENTS.md` interaction).
8. Accepting manual cleanup of retired template principles instead of adding a manifest.
