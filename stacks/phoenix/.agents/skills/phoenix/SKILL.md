---
name: phoenix
description: Phoenix application structure, contexts, scopes, authentication, routing, configuration, and web security. Use when reading or changing lib/*_web/**, context modules in lib/, router.ex, endpoint.ex, or config/*.exs, and before running any mix phx.* generator.
---

# Phoenix

The rules of the installed version are in `deps/phoenix/usage-rules/`. Read them for more examples.
If they disagree with the skills of this project, the skills win.

## Architecture

- Keep domain logic and Ecto queries inside context modules (`lib/<app>/`), not in controllers, LiveViews, or components.
- Keep `lib/<app>_web/` thin: translate requests/events to context calls and render responses.
- Let a context own its schemas. Other contexts call its public functions, not its tables.
- Use `Phoenix.PubSub` for decoupled real-time updates across LiveViews. Broadcast from the context.
- Use the included `Req` for HTTP requests, no other HTTP client.

## Generators

- Start new resources with `mix phx.gen.live`, `phx.gen.html`, `phx.gen.json`, or `phx.gen.context`, then adapt the result. Read `mix help phx.gen.live` first.
- Run `mix phx.gen.auth` before generating resources. It creates the scope that later generators use.
- Always pass `--no-agents-md` to `mix phx.new` and `mix phx.gen.auth`. Otherwise they change `AGENTS.md`.

## Scopes and Authentication

These rules apply as soon as `mix phx.gen.auth` ran or the project has its own scope.

- Pass the scope (`current_scope`) as first argument to context functions, and filter every query by it. This is the access control of the application.
- Never take the acting user or tenant from request parameters.
- `phx.gen.auth` assigns `current_scope`, not `current_user`. Use `@current_scope.user`.
- Routes that require login: a scope with `pipe_through [:browser, :require_authenticated_user]`. LiveViews go into its existing `live_session :require_authenticated_user`.
- LiveViews that work with and without login: the existing `live_session :current_user`.
- Define each `live_session` name only once. Add routes to the existing block.
- An error about a missing `current_scope` means that the route is in the wrong `live_session`, or that it was not passed to `<Layouts.app>`. Fix that, do not add a fallback.
- When you add a route, say in which scope, pipeline, and `live_session` it is, and why.

## Routing

- `scope "/admin", AppWeb.Admin` already prefixes the modules inside. Do not repeat the prefix or add an `alias`.
- Use verified routes (`~p"/..."`) rather than string-concatenated paths.
- `Phoenix.View` is no longer part of Phoenix.

## Configuration

- Read environment variables and secrets only in `config/runtime.exs`. It runs at every start, also in releases.
- `config/config.exs`, `dev.exs`, `test.exs`, and `prod.exs` are evaluated when the project is built. Never read environment variables there.
- Read settings inside functions with `Application.fetch_env!/2`. Use `Application.compile_env/3` only in a module body, for values that the compiler needs.
- Raise with a clear message when a required production value is missing, as the generated code does for `SECRET_KEY_BASE`.
- Keep secrets out of `config/*.exs`. The generated `secret_key_base` values for development and tests are the exception.

## Security

- Never pass external input to `raw/1`, `Code.eval_*`, `System.cmd/3`, or `:os.cmd/1`.
- Decode external Erlang terms only with `Plug.Crypto.non_executable_binary_to_term/2` and `[:safe]`, and only after verifying a signature. `:erlang.binary_to_term/2` is not safe, even with `[:safe]`.
- Do not build request URLs from external input. `base_url` of `Req` is no protection, because an absolute URL replaces it.
- Accept only known content types for uploads, and never send an uploaded file with the content type that the client chose.
- List the allowed origins for CORS and `check_origin` explicitly.
- Keep `:protect_from_forgery` and `:put_secure_browser_headers` in the `:browser` pipeline.

## Running

- Use `mise run setup` (`mix setup`) for initial deps, database, and asset setup.
- Never start `mix phx.server` from automated agent runs unless explicitly requested.

## Testing

- Use `ConnCase` for controllers and plugs. Test the context for business rules and the controller for status, redirect, and rendering.
- `mise run test` creates and migrates the test database.
- Tests that use the database can be `async: true` only with PostgreSQL.
- Test that one scope cannot read or change the data of another.
- Prefer explicit fixtures or factories in `test/support/fixtures/` over hidden global seed data.
