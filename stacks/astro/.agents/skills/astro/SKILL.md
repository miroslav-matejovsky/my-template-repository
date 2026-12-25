---
name: astro
description: Astro pages, components, layouts, islands, content collections, images, environment variables, and rendering. Use when reading or changing any .astro file, astro.config.ts, src/content.config.ts, or anything in src/pages/, src/components/, src/layouts/, src/content/, or public/, and when an Astro check or build fails.
---

# Astro

## Tooling

- Astro 7 differs from many examples. Check the types in `node_modules/astro/` and the guides at https://docs.astro.build before using an API from memory.
- Add official integrations with `pnpm exec astro add <name>`. It also changes `astro.config.ts`.
- Nothing in `.astro/` or `dist/` may be modified or committed.
- Keep `typescript` at version 6. `astro check` does not support version 7.
- Never start `astro dev` from automated agent runs unless explicitly requested. Then it runs in the background: use `pnpm exec astro dev status`, `logs`, and `stop`, and stop it when done.

## Structure

- `src/pages/` contains only routes, `src/layouts/` page frames, `src/components/` reusable markup, `src/lib/` logic in plain TypeScript.
- Every `.astro`, `.md`, and `.ts` file in `src/pages/` becomes a route, except names that start with `_`. A test file there breaks the build.
- Keep the code at the top of an `.astro` file short: read props, load data, call `src/lib/`.
- Type props with `interface Props`.
- Use `<style>` in the component. It applies only there. Put global styles into one file that the layout imports.

## Browser JavaScript

- The code at the top of an `.astro` file runs during the build or on the server, never in the browser. `<script>` runs only in the browser.
- Send no JavaScript by default. Try HTML and CSS first, then a `<script>`, then a framework component.
- Framework components are static without a `client:*` directive. Prefer `client:visible` or `client:idle` to `client:load`.
- Pass data to a `<script>` in `data-*` attributes. Props of `client:*` components and `data-*` values are public.

## Rendering

- Pages are static by default. For pages that depend on the request, add an adapter and set `export const prerender = false` in that page. Explain the choice in `astro.config.ts`.
- Static pages with parameters, such as `[slug].astro`, need `getStaticPaths()`.
- A line break between inline elements produces no space. Write `{" "}` where a space is needed.
- Close every tag. The compiler rejects invalid markup.

## Content and Images

- Define collections in `src/content.config.ts`, each with a `loader` from `astro/loaders` and a `schema` with `z` from `astro/zod`.
- Read entries with `getCollection()` and `getEntry()`, and render them with `render(entry)`, all from `astro:content`. Entries have an `id`, no `slug`.
- `Astro.glob()`, `type: "content"`, and `entry.render()` no longer exist.
- Put images into `src/` and show them with `<Image />` from `astro:assets`. Files in `public/` are copied without optimization.

## Environment and Security

- Declare variables in `env.schema` of `astro.config.ts` with `envField`, and import them from `astro:env/server` or `astro:env/client`. A missing or invalid public value stops the build, but only if some code imports one of these modules.
- Declare secrets with `context: "server", access: "secret"`. They are checked when they are used. With `env.validateSecrets: true`, the build checks them together with the public values.
- Never pass external input to `set:html`.
- Validate parameters, forms, and request bodies with Zod in every endpoint and action.

## Testing

- Test logic in `src/lib/` without Astro.
- Test components and pages in `test/` with `experimental_AstroContainer` from `astro/container`, as in `test/index.test.ts`. Check the text and links that a visitor sees, not the whole HTML.
- Content collections are empty in tests. Let the page load the entries and pass them to a component as props, and test the component.
