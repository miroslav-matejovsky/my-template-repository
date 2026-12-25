# Phoenix Setup

How to create the application in a new project after `mise run init phoenix`. Tested with
Phoenix 1.8.19, Elixir 1.20.5, and Erlang 29.2.1 in December 2026.

## Create the Application

Commit the result of `init` first, so that you can review what the generator adds. Then run:

```sh
mise x -- mix archive.install hex phx_new
mise x -- mix phx.new . --app my_shop --no-agents-md --no-install
mise run setup
mise run all
```

`phx.new` asks three questions:

| Question | Answer | Reason |
| --- | --- | --- |
| Directory already exists, continue? | `y` | The project folder is the target. |
| Overwrite `README.md`? | `n` | Keeps the project's own file. |
| Overwrite `.gitignore`? | `n` | The project's file covers everything the generated one does, and also protects secrets. |

`setup` downloads the dependencies and creates the development database. With PostgreSQL, the
server must run first, and its login must match `config/dev.exs` and `config/test.exs`.

## Options

These choices are hard to change later:

| Option | When |
| --- | --- |
| `--app my_shop` | Always. The folder name is the default, and a name with `-` is not allowed. |
| `--no-agents-md` | Always. Without it, `phx.new` replaces `AGENTS.md` without asking. |
| `--database sqlite3` | For small applications without a database server. The default is PostgreSQL. Only PostgreSQL can run database tests in parallel. |
| `--binary-id` | For UUIDs instead of numbers as primary keys. |
| `--no-html --no-assets` | For a pure JSON API. |
| `--no-ecto` | Without a database. The `db-reset` task then has no function. |

`mise x -- mix help phx.new` lists all options.

## Next Steps

1. **Authentication.** Run `mise x -- mix phx.gen.auth Accounts User users --no-agents-md`
   before generating other resources. It creates the scope that later generators use to limit
   data to its owner. Then run `mise x -- mix deps.get` and `mise x -- mix ecto.migrate`.
2. **Credo.** Add `{:credo, "~> 1.7", only: [:dev, :test], runtime: false}` to `mix.exs`. Then
   copy the `all` task from `.mise/conf.d/phoenix.toml` to `.mise/config.toml` and add
   `{ task = "lint" }`. Updates replace the file in `conf.d/`, but not `config.toml`.
3. **Live reload on Linux.** It needs `inotifywait` from the package `inotify-tools`.
4. **Security.** Run `mise run audit` regularly and before each release. It is not part of `all`,
   because it needs the network and can fail without a change in the project.
5. **Deployment.** `mise x -- mix phx.gen.release` creates the start and migration scripts,
   `--docker` also a `Dockerfile`. Production reads its settings in `config/runtime.exs`:
   `SECRET_KEY_BASE`, `DATABASE_URL` (`DATABASE_PATH` with SQLite), `PHX_HOST`, `PORT`, and
   `PHX_SERVER`. Set `PHX_HOST` explicitly, its default is `example.com`.

## Known Problems

- `phx.gen.auth` with SQLite creates a migration that fails with `unknown option :collate`
  (Phoenix 1.8.19 with `ecto_sql` 3.15.0). Change `collate: :nocase` to `collation: :nocase` in
  the migration. Do not remove it, or email addresses become case-sensitive.

## Source of the Skills

The skills condense the rules that Phoenix writes into the `AGENTS.md` of new applications, its
guides, and our own conventions:

| Skill | Source in the [Phoenix repository](https://github.com/phoenixframework/phoenix/tree/v1.8.19) |
| --- | --- |
| `elixir` | `usage-rules/elixir.md` |
| `phoenix` | `usage-rules/phoenix.md`, `installer/templates/usage-rules/`, `priv/templates/phx.gen.auth/AGENTS.md.eex`, `guides/security.md`, `guides/authn_authz/scopes.md` |
| `ecto` | `usage-rules/ecto.md`, `guides/security.md` |
| `liveview` | `usage-rules/liveview.md`, `usage-rules/html.md`, `installer/templates/usage-rules/` |

The full rules of the installed version are in `deps/phoenix/usage-rules/` of every project.

To update the skills for a new Phoenix version, compare these files in a clone of Phoenix:

```sh
git diff v1.8.19 <new tag> -- usage-rules installer/templates/usage-rules priv/templates/phx.gen.auth/AGENTS.md.eex
```
