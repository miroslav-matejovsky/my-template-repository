---
name: astro
description: Astro framework, TypeScript, Biome, and Vitest conventions. Use when reading or changing any .astro, astro.config.*, package.json, biome.json, tsconfig.json, vitest.config.*, or src/**/*.{ts,tsx,js,jsx,css} file, and when a build, lint, typecheck, or test run fails.
---

# Astro

## Tooling

- Use TypeScript LSP for navigation, references, and type diagnostics.
- Use `pnpm` as the package manager; do not mix `npm` or `yarn` lockfiles.
- Inspect installed package types under `node_modules/` or run `pnpm exec astro --help` instead of guessing APIs.
- Nothing in `node_modules/`, `.astro/`, or `dist/` may be modified or committed.
- Run `mise run all` after code changes (`clean`, `fmt`, `lint`, `check`, `test`, `build`).

## Style and Architecture

- Default to static or server-rendered `.astro` components with zero client JavaScript.
- Add client islands (`client:load`, `client:visible`, `client:idle`) only where browser interactivity is actually needed.
- Use strict TypeScript (`astro/tsconfigs/strict`) and validate external data and content collections with Zod schemas at boundaries.
- Keep `.astro` frontmatter concise; move reusable business or data logic into pure TypeScript modules under `src/lib/`.
- Keep component props typed explicitly (`interface Props`).

## Documentation

- Document exported TypeScript modules, functions, and non-obvious components with JSDoc; no `README.md` inside `src/` code folders.
- Document Astro config choices (output mode, adapters, integrations) in `astro.config.*`.

## Testing

- Use Vitest configured with `getViteConfig` from `astro/config` in `vitest.config.ts`.
- Unit-test pure logic in `src/lib/` and render critical Astro components with the Astro Container API where useful.
- Keep tests deterministic; avoid real network calls and timing-dependent waits.
- Never start `astro dev` from automated agent runs unless explicitly requested.
