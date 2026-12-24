# High-Level Plan: Template Update Mechanism

High-level guide from resolving open questions to delivering the update tasks.
Detailed step-by-step specifications belong in `dev/plans/` once the open questions
are answered.

## Phase 1: Resolve Open Questions

Review [open-questions.md](open-questions.md) and confirm decisions on:

1. Decoupling the 3 mixed `dev/` README files (`backlog`, `issues`, `principles`).
2. Scope boundaries (`dev/` + `.agents/skills/` only vs `AGENTS.md` / `dev.py`).
3. `mise` task names (`update-dev`, `update-skills`, `update-template`).
4. Auto-discovery and shared-skill behavior for `update-skills`.
5. Default `TEMPLATE_REPO` URL protocol (HTTPS vs SSH) based on repo visibility.
6. Clean-tree check scope (target paths only vs entire repository).
7. Workflow convention for local skill/principle edits vs upstreaming.
8. Accepting manual cleanup of retired template principles (no manifest).

## Phase 2: Prepare `dev/` Blueprints (If Approved in Q1)

- Separate template conventions from project-specific index sections in
  `dev/backlog/README.md`, `dev/issues/README.md`, and `dev/principles/README.md`.
- Verify `mise run dev --detailed` covers the removed manual index views cleanly.
- Update `.mise/template/check.py` to fail if duplicate skill names exist across
  `.agents/skills/` and `stacks/*/.agents/skills/`.

## Phase 3: Create Implementation Plan and Build (TDD)

Move to a structured plan under `dev/plans/` covering:

1. Add `TEMPLATE_REPO` and `TEMPLATE_BRANCH` defaults under `[env]` and shortcut tasks
   under `[tasks.*]` in `.mise/config.toml`.
2. Write offline unit tests in `.mise/template/test_template.py` using temporary local
   Git repositories (template repo + derived repo) covering `dev` updates, `skills`
   updates, preservation of project files, guardrails, and `--dry-run`.
3. Implement `.mise/tasks/update-template.py` (Python stdlib, cross-platform including
   Windows read-only `.git` temp cleanup and `-c core.symlinks=false`).
4. Ensure executable permission (`git add --chmod=+x`), LF line endings, and passing
   `mise run all`.

## Phase 4: Documentation and Live Verification

- Update `docs/tooling.md`, `.mise/tasks/README.md`, `README.md`, and `.agents/README.md`
  with task usage, configuration overrides (`.mise/config.local.toml`), and the convention
  for local vs upstream skill edits.
- Document live verification in root `.todo` (test against a real derived project on
  Linux and Windows after merging changes to `main`).
