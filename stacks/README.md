# Stacks

Self-contained language and framework packs for new projects created from this template.
Stacks stay inactive inside `stacks/` so maintaining the template repository does not
install every language's toolchain.

Derived projects currently target one primary language stack at a time.

## Available Stacks

| Stack | Type | Provides |
| --- | --- | --- |
| `go` | Language | `.mise/conf.d/go.toml`, `.mise/tasks/{deadcode,test}.py`, `.golangci.yml`, `.go-arch-lint.yml`, `.agents/skills/go/SKILL.md`, `.claude/settings.go.json` |
| `elixir` | Language | `.mise/conf.d/elixir.toml`, `.mise/tasks/test.py`, `.agents/skills/elixir/SKILL.md`, `.claude/settings.elixir.json` |
| `phoenix` | Framework overlay | `.mise/conf.d/phoenix.toml`, `.agents/skills/phoenix/SKILL.md` (copy on top of `elixir`) |
| `astro` | Framework / TS | `.mise/conf.d/astro.toml`, `.mise/tasks/test.py`, `biome.json`, `.agents/skills/astro/SKILL.md`, `.claude/settings.astro.json` |

## Setting Up a New Project

1. Copy the stack you need into the repository root.

   Linux / macOS:

   ```sh
   cp -a stacks/go/. .
   ```

   For Elixir + Phoenix, copy `elixir` first and `phoenix` second:

   ```sh
   cp -a stacks/elixir/. .
   cp -a stacks/phoenix/. .
   ```

   PowerShell (Windows):

   ```powershell
   Copy-Item -Recurse -Force stacks/go/* .
   ```

2. Remove template-only files:

   ```sh
   rm -rf stacks .mise/conf.d/template.toml .mise/template
   ```

   PowerShell:

   ```powershell
   Remove-Item -Recurse -Force stacks, .mise/conf.d/template.toml, .mise/template
   ```

3. Enable the language LSP for Claude Code (optional): copy `.claude/settings.<lang>.json`
   over `.claude/settings.json`, then remove `.claude/settings.<lang>.json`.

4. Update `.agents/README.md` with your active skill(s) and adjust `.vscode/settings.json`
   if needed.

5. Trust mise configuration and run checks once your project manifest exists:

   ```sh
   mise trust
   mise run all
   ```

## Maintaining Stack Tool Versions (Template Repo Only)

From the template repository root, check or bump pinned tool versions across all stacks:

```sh
mise run outdated-stacks
mise run outdated-stacks --bump
```
