---
name: liveview
description: Phoenix LiveView, HEEx, function components, forms, streams, JavaScript hooks, and assets. Use when reading or changing *.heex, any module with ~H, lib/*_web/live/**, lib/*_web/components/**, or assets/**, and when a LiveView test fails.
---

# LiveView

## Pages and Components

- Start every LiveView page with `<Layouts.app flash={@flash}>`. It also shows flash messages, so do not call `<.flash_group>` in LiveViews.
- When the project has authentication, also pass `current_scope={@current_scope}` to `<Layouts.app>`.
- Use the components of `core_components.ex`, such as `<.input>`, `<.button>`, and `<.icon name="hero-x-mark">`, before writing your own. Passing `class` to `<.input>` replaces all its default classes.
- Keep HEEx declarative; extract reusable markup into function components (`attr`, `slot`).
- Avoid LiveComponents unless a part of the page needs its own state and events.
- Put imports for all pages into `html_helpers` in `<app>_web.ex`.

## HEEx

- Use `{...}` in attributes and for values. Use `<%= ... %>` only in tag bodies, for blocks such as `if`, `cond`, `case`, and `for`.
- Repeat elements with `:for` or `<%= for ... do %>`, never with `Enum.each/2`.
- Put several classes into a list: `class={["px-2", @active && "font-bold", if(@error, do: "text-red-600", else: "text-black")]}`.
- Write comments as `<%!-- comment --%>`.
- Add `phx-no-curly-interpolation` to a tag that shows literal `{` or `}`.
- Give forms, buttons, and other key elements a unique, stable `id`. Tests use it.

## Lifecycle and Navigation

- `mount/3` runs twice: for the HTTP request and for the connection. Subscribe and start timers only when `connected?(socket)`.
- Keep `handle_event/3` and `handle_info/2` callbacks focused; delegate business rules to contexts.
- Check permissions in `handle_event/3` too. The client can send any event with any value.
- Name LiveViews with the suffix `Live`, for example `AppWeb.ProductLive`.
- Navigate with `<.link navigate={...}>`, `<.link patch={...}>`, `push_navigate/2`, and `push_patch/2`. `live_redirect` and `live_patch` are deprecated.

## Forms

- Assign forms with `to_form/2`, from a changeset or from params, and render only the form:

  ```heex
  <.form for={@form} id="product-form" phx-change="validate" phx-submit="save">
    <.input field={@form[:name]} type="text" label="Name" />
  </.form>
  ```

- Never use a changeset in HEEx, and never use `<.form let={f}>`.

## Streams

- Use streams for large or unbounded lists instead of keeping large collections in socket assigns.
- The parent needs an `id` and `phx-update="stream"`. Each child needs an `id`: items the one from the stream, the text for the empty list its own:

  ```heex
  <div id="messages" phx-update="stream">
    <div id="messages-empty" class="hidden only:block">No messages yet</div>
    <div :for={{id, message} <- @streams.messages} id={id}>{message.text}</div>
  </div>
  ```

- Append with `stream(socket, :messages, [message])`, prepend with `at: 0`, and delete with `stream_delete/3`.
- Two examples in `deps/phoenix/usage-rules/liveview.md` of Phoenix 1.8 are wrong: `at: -1` appends instead of prepending, and the text for the empty list has no `id`, which fails in tests.
- Streams cannot be enumerated, filtered, or counted. To filter, load the data again and pass `reset: true`. Keep counts in their own assign.
- When another assign changes how an item looks, insert that item again with `stream_insert/3`.
- `phx-update="append"` and `"prepend"` are deprecated.

## JavaScript and CSS

- Only `assets/js/app.js` and `assets/css/app.css` are bundled. Import vendor code there, no external `src` or `href` in layouts.
- Never write a plain `<script>` in HEEx. For small hooks use a colocated hook, whose name starts with a dot:

  ```heex
  <input id="phone" name="phone" phx-hook=".Phone" />
  <script :type={Phoenix.LiveView.ColocatedHook} name=".Phone">
    export default { mounted() { /* this.el */ } }
  </script>
  ```

- Put larger hooks into `assets/js/` and pass them to `LiveSocket` in `app.js`.
- An element with `phx-hook` needs a unique `id`. Add `phx-update="ignore"` when the hook changes its own DOM.
- Return or rebind the socket from `push_event/3`.
- Tailwind v4 is configured in `app.css`. Keep its `@import` and `@source` lines, add no `tailwind.config.js`, and avoid `@apply`.

## Testing

- Use `Phoenix.LiveViewTest`: `live/2`, `element/2`, `has_element?/2`, `render_change/2`, `render_submit/2`, `render_click/2`.
- Select elements by the `id` from the page: `assert has_element?(view, "#product-form")`. Do not compare raw HTML or long texts.
- When a selector does not match, print only the relevant part with `LazyHTML.from_fragment/1` and `LazyHTML.query/2`. `LazyHTML.filter/2` checks only the root elements.
- After sending a message to a LiveView, call `render(view)`. It waits until the message is handled.
