---
name: phoenix
description: Phoenix web framework, LiveView, HEEx, and Ecto conventions. Use when reading or changing Phoenix web files (lib/*_web/**, *.heex, router.ex, endpoint.ex), Ecto schemas/migrations (priv/repo/**), or Phoenix config files.
---

# Phoenix

## Architecture

- Keep domain logic and Ecto queries inside context modules (`lib/<app>/`), not in controllers, LiveViews, or components.
- Keep `lib/<app>_web/` thin: translate requests/events to context calls and render responses.
- Validate all external and form inputs with `Ecto.Changeset` at context boundaries.
- Preload associations explicitly in contexts to avoid N+1 queries.
- Use `Phoenix.PubSub` for decoupled real-time updates across LiveViews.

## LiveView and HEEx

- Keep HEEx templates declarative; extract reusable markup into function components (`attr`, `slot`).
- Use `stream/3` for large or unbounded lists instead of keeping large collections in socket assigns.
- Handle both disconnected (initial HTTP) and connected (`connected?(socket)`) mount cleanly.
- Use verified routes (`~p"/..."`) rather than string-concatenated paths.
- Keep `handle_event/3` and `handle_info/2` callbacks focused; delegate business rules to contexts.

## Tooling

- Check installed Phoenix, LiveView, and Ecto docs via `mix run -e "IEx.Helpers.h(Phoenix.LiveView)"` or local `deps/` docs.
- Use `mise run setup` (`mix setup`) for initial deps, database, and asset setup.
- Never start `mix phx.server` from automated agent runs unless explicitly requested.

## Testing

- Use `DataCase` for context/schema tests, `ConnCase` for controllers, and `Phoenix.LiveViewTest` (`live/2`, `element/2`, `render_click/2`, `render_submit/2`, `has_element?/2`) for LiveViews.
- Assert on semantic elements and state changes rather than brittle raw HTML strings.
- Prefer explicit fixtures or factories in `test/support/fixtures/` over hidden global seed data.
