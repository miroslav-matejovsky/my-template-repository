---
name: go
description: Go conventions, tooling, and tests. Use when reading or changing any .go file, go.mod, or the linter configuration, and when a build, lint, or test run fails.
---

# Go

## Tooling

- Use `gopls` for navigation and references.
- Look up APIs with `go doc <package>.<Symbol>` (or `go doc <package>`) against the locked module version instead of relying on memory.
- Nothing in `vendor` may be modified or committed.
- Treat third-party dependencies as read-only.
- Run `mise run all` after code changes (`clean`, `tidy`, `fmt`, `vet`, `deadcode`, `arch-lint`, `lint`, `test`).

## Style

- Prefer idiomatic Go.
- Keep interfaces small.
- Define interfaces near consumers.
- Accept concrete types until abstraction is needed.
- Favor explicit code over generic frameworks.
- Keep package boundaries clear.
- Use contexts correctly.
- Do not store contexts in structs.
- Pass contexts explicitly.
- Channels are transport mechanisms, not architecture.
- Prefer explicit dependencies over service locators.
- Keep package APIs small and intentional.

## Documentation

- Document packages in `doc.go`, no `README.md` in Go packages.
- Document exported functions, types, constants, and variables.
- Document important internal functions when behavior is non-obvious.

## Testing

- Prefer table-driven tests when helpful.
- Use `require` from `testify` for assertions.
- Prefer deterministic tests over timing-based tests.
- Verify observable contracts, not internal implementation choices.
