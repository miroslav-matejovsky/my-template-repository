# Astro Setup

How to continue in a new project after `mise run init astro`. Tested with Astro 7.5.3,
TypeScript 6.0.3, Vitest 5.1.2, and Node 24.24.0 in December 2026.

## First Run

```sh
mise run all
```

It installs the packages, creates `pnpm-lock.yaml`, and checks, tests, and builds the start page.
Commit `pnpm-lock.yaml`. `mise run run` starts the development server.

The project already contains the application, because `pnpm create astro` works only in an empty
folder:

| File | Purpose |
| --- | --- |
| `package.json` | Packages. Commands are mise tasks, so it has no `scripts`. |
| `astro.config.ts` | Astro with its defaults: a static site |
| `tsconfig.json` | Strict type checks, and only syntax that Node can run directly |
| `vitest.config.ts` | Tests that can import `.astro` files |
| `biome.jsonc` | Formatter and linter for code and data. Markdown stays untouched. |
| `src/pages/index.astro`, `test/index.test.ts` | Start page and its test, to be replaced |

Updates replace only `biome.jsonc`. The other files belong to the project.

## Next Steps

1. **Address.** Set `site` in `astro.config.ts`. Sitemaps, feeds, and canonical links need it.
2. **Integrations.** Add only what a page needs, for example
   `mise x -- pnpm exec astro add react`, `tailwind`, `mdx`, or `sitemap`.
3. **Content.** For more than a few Markdown files, define a collection in
   `src/content.config.ts`.
4. **Pages on demand.** For pages that depend on the request, add an adapter, for example
   `mise x -- pnpm exec astro add node`. Everything else stays static.

## TypeScript Scripts

Node runs TypeScript directly, without a build step or a package such as `tsx`:

```sh
mise x -- node scripts/import.ts
```

`fmt`, `lint`, `check`, and `test` cover `scripts/` like the rest of the code. Scripts can use
modules from `src/lib/`. For regular use, add a task to `.mise/config.toml`:

```toml
[tasks.import]
description = "Import the product list"
run = "node scripts/import.ts"
```

## Package Versions

A new project has no lock file, so it gets the newest versions that `package.json` allows. The
file here needs a change only for a new major version.

TypeScript must stay at version 6. `astro check` does not support version 7 yet, although
`mise run deps` lists it.

## Source of the Skills

The skills condense these files of the [Astro repository](https://github.com/withastro/astro/tree/astro%407.5.3),
the Astro guides, and our own conventions:

| Skill | Source |
| --- | --- |
| `astro` | `AGENTS.md`, `examples/minimal/`, `examples/container-with-vitest/`, `packages/astro/CHANGELOG.md` (7.0.0), `packages/astro/src/types/public/config.ts` |
| `typescript` | `biome.jsonc`, `configs/tsconfig.base.json`, `.agents/skills/writing-comments/`, `.agents/skills/astro-developer/testing.md` |

To update the skills for a new Astro version, read the sections with "Major Changes" in
`packages/astro/CHANGELOG.md`, and compare the files in a clone of Astro:

```sh
git diff astro@7.5.3 <new tag> -- AGENTS.md biome.jsonc configs examples/minimal .agents/skills/writing-comments
```
