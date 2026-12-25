---
name: ecto
description: Ecto schemas, changesets, queries, migrations, and seeds. Use when reading or changing priv/repo/**, repo.ex, any module with Ecto.Schema, Ecto.Changeset, or Ecto.Query, and when a migration or database test fails.
---

# Ecto

## Schemas and Changesets

- Validate all external and form inputs with `Ecto.Changeset` at context boundaries.
- Never list fields that the server sets, such as `user_id` or `is_admin`, in `cast/3`. Set them on the struct.
- Read values with `Ecto.Changeset.get_field/2`, not `changeset[:field]`.
- Use the type `:string` in schemas, also for `:text` columns.
- Validations run only for changed values that are not `nil`. There is no `:allow_nil` option.
- Mark secrets with `redact: true`, so that they do not appear in logs.

## Queries

- Preload associations explicitly in contexts, including everything that a page renders, to avoid N+1 queries.
- Pin external values with `^`. In raw SQL and `fragment/1` use parameters, never string interpolation.
- Filter by the current scope in every query for user data.

## Migrations

- Create migrations with `mix ecto.gen.migration name_with_underscores`, so that the timestamp is right.
- Do not change a migration that ran outside your machine. Add a new one.
- Back `unique_constraint/3` and `foreign_key_constraint/3` with an index or reference in the database. A validation alone does not prevent concurrent duplicates.
- `mise run db-reset` deletes all development data. Ask before running it.

## Seeds and Tests

- `priv/repo/seeds.exs` needs its own `import Ecto.Query`. Make seeds safe to run twice.
- Use `DataCase` for context and schema tests. It rolls back every change after the test.
- Check validation errors with `errors_on/1` from `DataCase`.
