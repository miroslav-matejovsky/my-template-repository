---
name: elixir
description: Elixir conventions, Mix tooling, OTP patterns, and ExUnit tests. Use when reading or changing any .ex, .exs, mix.exs, .formatter.exs, or .credo.exs file, and when a compile, lint, or test run fails.
---

# Elixir

## Tooling

- Use ElixirLS for navigation, references, and diagnostics.
- Look up APIs against the locked dependencies with `mix run -e "IEx.Helpers.h(Module.fun)"` or local `deps/` docs instead of relying on memory.
- Nothing in `deps/` or `_build/` may be modified or committed.
- Treat third-party dependencies as read-only.
- Run `mise run all` after code changes (`clean`, `fmt`, `compile`, `test`, plus `lint` when Credo is configured).

## Style

- Prefer idiomatic Elixir: small pure functions, pattern matching, and clear pipelines.
- Use tagged tuples (`{:ok, value}`, `{:error, reason}`) for expected failures.
- Reserve exceptions (`!`) for programmer errors and supervision boundaries ("let it crash").
- Use OTP processes (`GenServer`, `Task`, `Supervisor`) for state, concurrency, or fault isolation, not for code organization.
- Avoid macros when plain functions or modules solve the problem.
- Keep module public APIs small and intentional; hide helpers with `defp`.
- Validate external inputs at module and process boundaries.

## Documentation

- Document modules with `@moduledoc` and public functions with `@doc`, no `README.md` inside Elixir module folders.
- Add `@spec` annotations on public APIs where types clarify contracts.
- Use `@moduledoc false` only for intentionally internal modules.

## Testing

- Use `ExUnit` with `async: true` whenever tests do not share mutable global state.
- Avoid `Process.sleep`; synchronize with process monitors, explicit messages, or `assert_receive`.
- Test observable contracts and return values, not internal process state.
