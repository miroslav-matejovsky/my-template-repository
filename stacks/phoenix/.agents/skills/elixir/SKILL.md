---
name: elixir
description: Elixir conventions, Mix tooling, OTP patterns, and ExUnit tests. Use when reading or changing any .ex, .exs, mix.exs, .formatter.exs, or .credo.exs file, and when a compile, lint, or test run fails.
---

# Elixir

## Tooling

- Use ElixirLS for navigation, references, and diagnostics.
- Look up APIs of the locked version with `mix help Module`, `mix help Module.fun/arity`, or in `deps/`, instead of relying on memory. `mix help <task>` explains Mix tasks.
- Nothing in `deps/` or `_build/` may be modified or committed.
- Treat third-party dependencies as read-only. Avoid `mix deps.clean --all`, it is almost never needed.
- While working, run one file with `mix test test/my_test.exs` or repeat failures with `mix test --failed`.
- Run `mise run all` after code changes (`clean`, `tidy`, `fmt`, `compile`, `test`). It covers `mix precommit`.
- Run `mise run audit` after changing dependencies. It reports retired packages and security advisories.

## Style

- Prefer idiomatic Elixir: small pure functions, pattern matching, and clear pipelines.
- Use tagged tuples (`{:ok, value}`, `{:error, reason}`) for expected failures.
- Reserve exceptions (`!`) for programmer errors and supervision boundaries ("let it crash").
- Use OTP processes (`GenServer`, `Task`, `Supervisor`) for state, concurrency, or fault isolation, not for code organization.
- Avoid macros when plain functions or modules solve the problem.
- Keep module public APIs small and intentional; hide helpers with `defp`.
- Validate external inputs at module and process boundaries.
- Define one module per file. Nested modules can cause cyclic compile dependencies.
- End predicate names with `?`. Reserve the `is_` prefix for guards.
- Use `Date`, `Time`, `DateTime`, and `Calendar` from the standard library, not a date package.

## Common Mistakes

- Lists have no index access. Use `Enum.at/2` or pattern matching, not `list[0]`.
- Structs have no `struct[:field]` access. Use `struct.field`.
- There is no `else if`. Use `cond` or `case`.
- Rebinding a variable inside `if`, `case`, or `cond` has no effect outside. Bind the result: `socket = if ..., do: ..., else: socket`.
- Never call `String.to_atom/1` on external input. Atoms are not garbage collected.
- `DynamicSupervisor` and `Registry` need a `:name` in their child spec to be found later.
- `Task.async_stream/3` exits the caller after 5 seconds per item. Set `:timeout` explicitly.

## Documentation

- Document modules with `@moduledoc` and public functions with `@doc`, no `README.md` inside Elixir module folders.
- Add `@spec` annotations on public APIs where types clarify contracts.
- Use `@moduledoc false` only for intentionally internal modules.

## Testing

- Use `ExUnit` with `async: true` whenever tests do not share mutable global state.
- Start processes with `start_supervised!/1`, so that they stop before the next test.
- Avoid `Process.sleep/1` and `Process.alive?/1`. Wait for an exit with `Process.monitor/1` and `assert_receive {:DOWN, ^ref, :process, ^pid, _}`. Wait for handled messages with `:sys.get_state(pid)`.
- Test observable contracts and return values, not internal process state.
