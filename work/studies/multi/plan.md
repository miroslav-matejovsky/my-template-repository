# High-Level Plan

The executable steps are in [`work/plans/project-setup/`](../../plans/project-setup/README.md).
Each step leaves `mise run all` passing.

| Step | Result |
| --- | --- |
| 1. File list | `stacks/template.toml` says for every file whether it is updated or kept. `template-check` verifies it. |
| 2. `init` | `mise run init <stack>` creates a clean project and its `.mise/template.toml`. A test builds a project for every stack. |
| 3. Sort the files | `stacks/common/` exists, ignore and attribute files are split, line endings are fixed. The test from step 2 catches mistakes. |
| 4. `update-template` | Updates follow `.mise/template.toml`. The old script and its shortcuts are gone. |
| 5. Live check | Manual: merge to `main`, create a real project, update it, on Linux and Windows. |

`init` comes before sorting the files, so that every move is checked by a real project build.
After step 5 this study can be removed.
