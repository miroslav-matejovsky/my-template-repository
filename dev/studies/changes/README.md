# Study: Splitting Principles and Renaming dev/

Evaluation of splitting `principles/` out of `dev/`, assessing dot-prefix placement, and
renaming `dev/` to a name that matches `backlog/`, `issues/`, `plans/`, and `studies/`.

Related files:

- [summary.md](summary.md): concise findings and recommendation.
- [open-questions.md](open-questions.md): decisions needed before implementation.
- [plan.md](plan.md): high-level path from decisions to implementation.
- [evidence/repo-inventory.md](evidence/repo-inventory.md): factual baseline (commit `6e70038`).

## 1. Objective

Address three related problems raised in the request:

1. Separate `principles/` from `backlog/`, `issues/`, `plans/`, and `studies/`.
2. Evaluate moving `principles/` outside `dev/` with a dot prefix (`.principles/`) vs
   other placement and visibility options.
3. Replace the `dev/` name with a clearer name that reflects its remaining contents.

## 2. Why `principles/` Does Not Belong in `dev/`

Repository inspection confirms two incompatible roles mixed under `dev/` (see
[evidence/repo-inventory.md](evidence/repo-inventory.md)):

| Dimension | `principles/` | `backlog/`, `issues/`, `plans/`, `studies/` |
| --- | --- | --- |
| Nature | Enduring truths and decision criteria | Transient working records |
| Lifespan | Permanent; outlives code and frameworks | Deleted when done (Git keeps history) |
| Ownership | Project-owned; diverges per derived repo | Folder structure and READMEs synced from template |
| Audience | Normative constraint on every decision | Day-to-day discovery, tracking, and execution |

Concrete friction already observed in this repository:

1. **Special-case exclusion in `update-template.py`**:
   `.mise/tasks/update-template.py` defines `EXCLUDED_DEV_DIRS = frozenset({"principles"})`,
   and five files repeat the awkward caveat `(excluding principles)` solely because
   `principles/` sits inside `dev/`. Splitting them eliminates this exception completely.
2. **Mismatched logic in `dev.py`**:
   `.mise/tasks/dev.py` implements work-item summarization for `plans` (step counts),
   `studies` (`open-questions.md`), `issues` (severity/status), and `backlog`
   (value/effort), while `principles` has no work-item behavior.
3. **Why `dev/` itself is a poor name**:
   - In software repos, `dev/` normally means local dev scripts, Docker/seed setup, or
     dev environment tooling, not working notes and plans.
   - `mise run dev` sounds like "start the dev server" rather than "summarize plans,
     studies, issues, and backlog".
   - `.vscode/settings.json` had to override the `dev` folder icon to `"docs"` because
     `dev` does not convey documentation or working records.
   - `README.md` needs a long explanation just to clarify what `dev/` is for.

## 3. Evaluating Placement and Dot-Prefix for Principles

First, keep the noun **`principles`**. It is plain, established in `AGENTS.md` and
`plans/README.md`, and more exact than alternatives (`rules` overlaps `AGENTS.md`,
`standards` sounds bureaucratic, `tenets` and `charter` add unnecessary jargon).

The real design choice is **where `principles` lives** and **whether it gets a dot
prefix**.

### Analysis of Dot-Prefixing `.principles/`

Dot-prefixes behave differently across environments (verified in
[evidence/repo-inventory.md](evidence/repo-inventory.md)):

- **In VS Code Explorer and GitHub web UI**: Tracked dot-folders are visible and sort at
  the **top** of the repository tree alongside `.agents/`, `.claude/`, `.mise/`, and
  `.todo`.
- **In POSIX CLI and search tools**: `ls`, `rg` (ripgrep), `fd`, and shell globs (`*`)
  **hide or skip dot-folders by default** unless `-a` or `--hidden` is passed.
- **In this repo's own conventions**:
  - Every existing dot-folder (`.agents`, `.claude`, `.git`, `.github`, `.mise`,
    `.vscode`) is tool or platform configuration.
  - `.todo` is the only human/agent working file with a dot prefix, and it is transient.
  - Core human-authored governance and enduring documentation (`AGENTS.md`, `README.md`,
    `docs/`) have **no** dot prefix.
  - `.mise/tasks/dev.py` and `.mise/tasks/update-template.py` both skip names starting
    with `.` by default.

Pros of `.principles/`:

- Pins principles to the top of VS Code and GitHub trees near `.agents/` and `.todo`.
- Visually separates principles from both app code (`src/`, `cmd/`, `lib/`) and the
  working-records folder.
- Removes `EXCLUDED_DEV_DIRS` from `update-template.py`.

Cons of `.principles/`:

- **CLI and search blind spot**: `ls`, `rg`, and `fd` skip `.principles/` by default.
  Humans and agents searching the repository without `--hidden` miss enduring rules.
- **Inverted permanence signal**: Giving enduring engineering truths a dot prefix while
  leaving temporary working records (`work/`) without a dot makes permanent truths look
  like hidden tool config and disposable scratch work look like a primary repo folder.
- **Tool-config confusion**: New contributors expect `.name/` to be consumed by a tool
  (like `.mise/` or `.vscode/`), not to hold human architectural principles.

### The Dot-Prefix Inversion Insight

If a dot prefix is used to separate the two kinds of files, putting it on the
**transient working records** (`.work/`) instead of **enduring principles**
(`docs/principles/` or `principles/`) is more consistent with this repository:

- `.todo` (short-lived actions) and `.work/` (medium-lived studies, plans, issues,
  backlog) sit together as dot-prefixed non-product working state.
- `docs/` (and `principles/`) stay visible non-dot folders alongside `AGENTS.md` and
  `README.md`.
- Default `rg` and `fd` searches find enduring principles and docs while skipping noisy
  drafts and hypotheses in `.work/` unless `.work` is searched explicitly.

Trade-off of `.work/`: searching studies, issues, or backlog from the CLI requires
passing `.work` or `--hidden`, and plain `ls` hides `.work/`.

### Comparison of Principles Locations

| Option | Path | Root Clutter | IDE / GitHub Visibility | CLI / `rg` / `ls` Visibility | Semantic Fit | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | `docs/principles/` | None | Under `docs/` | Visible | Strong; `AGENTS.md` defines `docs/` for architecture and design | **Recommended** |
| P2 | `principles/` | +1 visible dir | Root, alphabetical | Visible | Strong; top-level authority equal to `docs/` | Good alternative |
| P3 | `.principles/` | +1 dot dir | Top of tree | Hidden by default | Mixed; looks like tool config; inverts permanence | Viable if IDE top-pinning is priority |
| P4 | `.agents/principles/` | None | Under `.agents/` | Hidden by default | Poor; implies AI-only, contradicts `README.md` | Reject |

Note on P1 (`docs/principles/`) vs P2 (`principles/`):

- `docs/principles/` avoids adding another top-level folder to every derived project and
  places principles naturally beside architecture and tooling docs in `docs/README.md`.
- `principles/` at root gives higher standalone prominence if you consider principles
  above technical reference docs (`docs/`), at the cost of one extra root folder.

## 4. Naming Candidates for the Former `dev/` Folder

The remaining four subfolders (`backlog/`, `issues/`, `plans/`, `studies/`) should keep
their own names; each is already clear and accurate.

The parent folder needs a name that:

1. Covers all four subfolders: discovery (`studies`), defects (`issues`), queued items
   (`backlog`), and execution specs (`plans`).
2. Does not collide with Go, Elixir, Phoenix, Astro, Node, Python, or `.mise/tasks/`.
3. Is short, plain English, and works naturally as a `mise` task (`mise run <name>`,
   `mise run update-<name>`).
4. Works equally for human teams and AI agents (no AI-only names like `agents/` or
   `prompts/`).

### Candidate Evaluation

| Candidate | Task Names | Fits All 4 Subfolders | Collisions | Plain & Short | Verdict |
| --- | --- | --- | --- | --- | --- |
| `work/` (or `.work/`) | `work`, `update-work` | High; mirrors "Working records" in `dev/README.md` | None (`go.work` is a file) | Yes (4 chars) | **Recommended** |
| `workbench/` | `workbench`, `update-workbench` | High; clear craft/planning metaphor | None | Longer (9 chars) | Strong runner-up |
| `wip/` (or `.wip/`) | `wip`, `update-wip` | Medium-High; screams transient, weaker for queued `backlog` | None (matches `mirmat-wip` style) | Yes (3 chars, abbrev.) | Good runner-up |
| `records/` | `records`, `update-records` | Medium-High; neutral | None | Sounds archival/permanent | Runner-up |
| `planning/` | `planning`, `update-planning` | Medium; `planning/plans/` stutters; weak for `issues` | None | Medium | Weak |
| `tasks/` | `tasks`, `update-tasks` | Low-Medium; poor fit for `studies` | **High**: `.mise/tasks/` | Yes | Reject |
| `workspace/` | `workspace`, `update-workspace` | Medium | **High**: Go/pnpm/VS Code/Cargo workspaces | Long | Reject |
| `tracking/` | `tracking`, `update-tracking` | Medium; `studies` and `plans` are not just tracking | None | Awkward task name | Reject |
| `delivery/` | `delivery`, `update-delivery` | Medium | None | Agile jargon | Reject |
| `eng/` | `eng`, `update-eng` | Too broad; principles would still fit under `eng/` | None | Same vagueness as `dev/` | Reject |
| `notes/` | `notes`, `update-notes` | Low; understates executable `plans/` and `issues/` | None | Yes | Reject |
| Flatten to root | n/a | Loses shared `README.md` and single sync boundary | Clutters root (+4 dirs) | No | Reject |

Why **`work/`** wins:

- Exact semantic match: `dev/README.md` already opens with "Working records used to
  understand and evolve this repository."
- Natural subpaths: `work/studies/`, `work/plans/`, `work/issues/`, `work/backlog/`.
- Natural CLI commands: `mise run work` (show current work overview), `mise run work -d`,
  and `mise run update-work` (update working-record guides from template).
- Frees up the name `dev` so it is never confused with dev servers or dev scripts.

## 5. Whole-Repository Layout Comparison

How a derived project root (for example, a Go project) looks under the four viable
pairings:

### Layout A (Recommended): `docs/principles/` + `work/`

No new dot-folders. Enduring docs and principles live under `docs/`; transient working
records live under `work/`.

```text
<project-root>/
+-- .agents/           # agent skills
+-- .claude/           # Claude Code config
+-- .github/           # GitHub config
+-- .mise/             # mise config and task scripts
+-- .vscode/           # VS Code settings
+-- .todo              # short-lived action items
+-- AGENTS.md          # points to docs/principles/
+-- CLAUDE.md
+-- README.md
+-- cmd/               # application code
+-- docs/              # enduring docs and principles
|   +-- README.md
|   +-- principles/
|   +-- tooling.md
+-- work/              # transient working records (template-synced READMEs)
    +-- README.md
    +-- backlog/
    +-- issues/
    +-- plans/
    +-- studies/
```

### Layout B (Inverted Dot-Prefix): `docs/principles/` + `.work/`

Enduring principles stay visible under `docs/principles/`; transient working records
sit with `.todo` as dot-prefixed non-product working state.

```text
<project-root>/
+-- .agents/
+-- .claude/
+-- .github/
+-- .mise/
+-- .vscode/
+-- .work/             # transient working records (next to .todo)
|   +-- README.md
|   +-- backlog/
|   +-- issues/
|   +-- plans/
|   +-- studies/
+-- .todo
+-- AGENTS.md
+-- CLAUDE.md
+-- README.md
+-- cmd/
+-- docs/
    +-- README.md
    +-- principles/
    +-- tooling.md
```

### Layout C (User's Initial Proposal): `.principles/` + `work/`

Principles pinned to top of IDE/GitHub tree; working records visible at root.

```text
<project-root>/
+-- .agents/
+-- .claude/
+-- .github/
+-- .mise/
+-- .principles/       # enduring principles (top-pinned in IDE/GitHub; CLI-hidden)
+-- .vscode/
+-- .todo
+-- AGENTS.md
+-- CLAUDE.md
+-- README.md
+-- cmd/
+-- docs/
+-- work/
    +-- README.md
    +-- backlog/
    +-- issues/
    +-- plans/
    +-- studies/
```

### Layout D (Peer Root Folders): `principles/` + `work/`

Both visible at root with no dot-prefix traps, at the cost of one more root folder.

```text
<project-root>/
+-- .agents/
+-- .claude/
+-- .github/
+-- .mise/
+-- .vscode/
+-- .todo
+-- AGENTS.md
+-- CLAUDE.md
+-- README.md
+-- cmd/
+-- docs/
+-- principles/        # enduring principles (visible peer of docs/)
+-- work/              # transient working records
```

## 6. Evaluation Against Repository Principles

Per `AGENTS.md`, bigger decisions must be evaluated against `dev/principles/`:

1. **Experimentation (`dev/principles/experimentation.md`)**:
   - Backward compatibility is not maintained; favor clean structure over migration
     layers.
   - Do not keep dual-path scanning (`dev/` + `work/`) or legacy task aliases
     (`update-dev` alongside `update-work`). Rename cleanly in one step.
   - Keep the layout simple enough to change again cheaply if experience proves a better
     fit.
2. **Configuration Is Documentation (`dev/principles/configuration.md`)**:
   - Folder names and `mise` task names act as repository-level configuration that
     communicates intent without reading scripts.
   - `work/` and `docs/principles/` (or `principles/`) are self-documenting and directly
     observable in every tool (`ls`, `rg`, `fd`, IDE, GitHub).
   - Dot-prefixing `.principles/` hides high-priority governing truths from default CLI
     inspection, pushing against observability.
3. **Evidence Before Assumption (`dev/principles/evidence.md`)**:
   - The split is driven by verified repo defects (`EXCLUDED_DEV_DIRS` in
     `update-template.py`, unused category handling in `dev.py`, icon override in
     `.vscode/settings.json`), not taste alone.
   - Trade-offs between IDE visibility and CLI visibility are stated explicitly; user
     preferences are isolated in [open-questions.md](open-questions.md) rather than
     assumed.

## 7. Impact on Tooling, Docs, and Derived Projects

Full file-by-file blast radius is listed in
[evidence/repo-inventory.md](evidence/repo-inventory.md). Key mechanical changes:

1. **`.mise/tasks/update-template.py` simplifies**:
   - Delete `EXCLUDED_DEV_DIRS = frozenset({"principles"})`.
   - Sync `<work>/README.md` and every `<work>/<folder>/README.md` with no special cases.
   - Rename target `"dev"` -> `"work"` and `[tasks.update-dev]` -> `[tasks.update-work]`.
2. **`.mise/tasks/dev.py` -> `.mise/tasks/work.py`**:
   - Scans `<work>/` (`plans`, `studies`, `issues`, `backlog`).
   - Dropping `principles` from `work.py` keeps the task 1:1 with the working-records
     folder (confirm in `open-questions.md` Q3).
3. **Existing derived projects**:
   - Older derived projects still holding `dev/` and the old `update-template.py` will
     see `(no matching files to update)` if they run `update-dev` against updated `main`
     (no crash, because `collect_dev_files` returns `[]` when `dev/` is absent).
   - Under the Experimentation Principle, no backwards-compatibility shim is warranted;
     derived repos adopt the new layout manually if desired.
4. **Documentation and editor settings**:
   - Update `AGENTS.md`, `README.md` (fixing existing `dev/study` typo too),
     `docs/README.md`, `docs/tooling.md`, `.mise/tasks/README.md`,
     `.mise/template/README.md`, `.todo`, and `.vscode/settings.json`.
   - Separating `principles` from `work/` also clarifies that the ASCII-only working
     record rule applies to `work/`, not necessarily to enduring principles (note
     `evidence.md` already contains a Unicode arrow).

## 8. Recommendation

Adopt **Layout A (`docs/principles/` + `work/`)** with `mise run work` and
`mise run update-work`:

- Splits enduring principles cleanly from transient working records.
- Eliminates `EXCLUDED_DEV_DIRS` in `update-template.py` and removes `dev/` ambiguity.
- Keeps principles visible to all CLI and search tools without adding root clutter.

If you strongly want a dot prefix to visually separate working records from enduring
docs, prefer **Layout B (`docs/principles/` + `.work/`)** over **Layout C
(`.principles/` + `work/`)**, because putting the dot on transient `.work/` matches
existing `.todo` and keeps enduring principles visible. If IDE/GitHub top-pinning of
principles is your primary goal and CLI hiding is acceptable, **Layout C
(`.principles/` + `work/`)** remains a clean, workable choice.
