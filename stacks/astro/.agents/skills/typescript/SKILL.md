---
name: typescript
description: TypeScript conventions, Node scripts, pnpm, Biome, and Vitest tests. Use when reading or changing any .ts, .tsx, .js, or .mjs file, package.json, tsconfig.json, biome.jsonc, or vitest.config.ts, and when a lint, type check, or test run fails.
---

# TypeScript

## Tooling

- Use the TypeScript LSP for navigation, references, and diagnostics.
- Look up APIs in the type definitions under `node_modules/<package>/` instead of relying on memory.
- Use only `pnpm`. Add packages with `pnpm add <name>`, and with `-D` when only development needs them.
- Nothing in `node_modules/` may be modified or committed. Commit `pnpm-lock.yaml`, but never edit it by hand.
- Define commands as tasks in `.mise/config.toml`, not as `scripts` in `package.json`.
- While working, run one test file with `pnpm exec vitest run src/lib/name.test.ts`.
- Run `mise run all` after code changes (`clean`, `fmt`, `lint`, `check`, `test`, `build`). `fmt` also sorts imports. Lint warnings fail the run.

## Style

- Prefer small functions and plain objects. Use a class only for state with behavior.
- Let the compiler infer local types. Declare the parameters and results of exported functions.
- Use `unknown` for values of unknown shape and narrow them. Avoid `any`, `as`, and `!`, because they switch the check off.
- Validate external data, such as files, environment variables, arguments, and HTTP responses, with a Zod schema (`import { z } from "astro/zod"`). Derive the type with `z.infer`.
- Describe alternatives as a union with a common field, such as `kind`, not as optional fields.
- Use a union of strings or an `as const` object instead of an `enum`.
- Wrap errors with context and keep the original: `new Error("...", { cause: error })`.
- Await every promise. Run independent work together with `Promise.all`.

## Imports

- Write relative imports with the file extension: `./name.ts`.
- Do not define path aliases such as `@/`. Node cannot resolve them in scripts.

## Scripts

- Put scripts into `scripts/` and run them with `node scripts/name.ts`. No build step or runner is needed.
- Node removes the types without checking them. `mise run check` checks scripts too.
- Scripts can import modules from `src/lib/`, but no `.astro` files or `astro:*` modules. Those exist only inside Astro.
- Keep the script file thin: read arguments with `parseArgs` from `node:util`, call a function, print the result. Put the logic into a module that a test can import without starting the script.
- Let errors end the script, so that the exit code is not 0.
- Load a local `.env` file with `node --env-file=.env scripts/name.ts`.
- Add a task to `.mise/config.toml` for a script that is used regularly.

## Documentation

- Document modules and exported functions with JSDoc, no `README.md` in `src/`.
- Describe what the caller needs: behavior, special results, thrown errors. Do not repeat names and types.
- Use `//` only for reasons that the code cannot show. Link the issue that makes a workaround necessary.
- Describe the code as it is, not what changed.

## Testing

- Put tests next to the code as `name.test.ts`. Import `test` and `expect` from `vitest`.
- Separate calculations from files, network, and time, and test the calculations directly.
- Pass dependencies as parameters instead of mocking modules. Use `vi.useFakeTimers()` for time.
