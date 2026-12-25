# Assessment

## Feasibility

High. Both commands were prototyped with the final file list. `init` ran for all four stacks.
`update-template` ran on Go and Elixir projects. See
[experiments](../../studies/multi/evidence/experiments.md).

## Risks

| Risk | Effect | Handling |
| --- | --- | --- |
| `init` runs in the tool repo | Most files deleted | Stops when `origin` matches `TEMPLATE_REPO`, and when changes are uncommitted. Deleted files can be restored from Git. |
| A stack file is not in the file list | Missing in projects | `template-check` fails. |
| A shared root file is not in the file list | Missing in projects | Not detected. Visible in the first project. A missing file is safer than a leaked one. |
| A shared file links to a tool file | Dead link in projects | The build test in step 02 fails. |
| `update.py` moves or changes its argument | `update-template` breaks in every existing project | The path `.mise/template/update.py` and its single argument are a fixed contract, stated in its docstring and tested. |
| An update runs new code from `main` | Broken `main` affects projects | Accepted. Clean Git state is required, so every change can be undone. |
| `.env` rule lost while splitting `.gitignore` | Secrets could be committed | Rule goes to `common`. A test checks it for every stack. |
| Windows file handling differs | `init` or `update-template` fails there | Checked by hand in step 05. |

## Dependencies

- Git, mise, and Python from the existing setup. No new packages.
- Merge of `mirmat-wip` to `main` before step 05.

## Validation

- `mise run all` after each step.
- Tests use temporary Git repositories. They need no network and no installed stack tools.
- Step 05 covers GitHub, Windows, and real stack tools.

## Rollback

- Steps 01 to 04: discard the changes in the working copy or revert the commit.
- After the merge: revert on `main`. Projects already created keep working, because they do
  not depend on the tool repo between updates.
