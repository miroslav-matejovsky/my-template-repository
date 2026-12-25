# Alternatives

| Alternative | Advantage | Why not |
| --- | --- | --- |
| Patterns in the file list, such as `work/*/README.md` | Shorter list | You cannot see which files are affected without checking the disk. The list is meant for review. |
| One file list per stack folder | List sits next to its files | Defaults for all stacks are no longer visible in one place. The list itself would need an exception when copying. |
| Defaults only in the tool repo, no file in the project | Nothing to keep in sync | A project cannot opt out for one file, and nothing local shows what an update will do. |
| Project file lists only exceptions | Very short file | Shows what is protected, but not what will be replaced. |
| Template defaults win over the project's file | Changed defaults reach old projects | An update could replace a file that the project chose to keep. |
| Mark template files with a comment inside each file | Visible in the file itself | JSON has no comments, and joined files have several sources. |
| Merge changes instead of replacing files | Keeps local edits | Needs the old template version and conflict handling. `keep` and `git restore` are enough. |
| Generate projects into a new folder instead of cleaning a copy | No deletion, no danger for the tool repo | Does not match the wanted flow of starting from a GitHub template copy. |
| Copier or Cookiecutter | Existing tools | An extra dependency and its own template language. Rejected in an earlier study. |
