## Core Rules

- Never commit changes. NEVER!
- Be pragmatic and don't overcomplicate things, focus on delivering value not perfection.
- Apply Boy Scout Rule: always leave the codebase cleaner than you found it.
- Communicate clearly and directly. Short sentences. Simple language.
- No praise. No filler. No fluff. No motivational text.
- Be concise in output. Be thorough in reasoning.
- Think before acting.
- Read existing files before changing code.
- Prefer editing existing files over rewriting whole files.
- Do not re-read files already read unless file may have changed.
- Keep solutions simple and direct.
- When unclear, explain problem and ask for clarification, or write note to local file and stop.
- After code changes, run `mise run all`. It must pass before the task is complete.
- Experimentation phase. Favor progress and clean code over backwards compatibility.
- Bigger decisions must be evaluated against principles defined in `dev/principles` folder.

## Skills

- Language, framework, and project conventions live in `.agents/skills/<name>/SKILL.md`.
- Before you read or change code, load every skill whose description matches the files you will touch.
- Skills add to this file. If they disagree, this file wins; report the conflict.
- When you are corrected on a convention, propose the correction for the matching skill.

## Documentation

- Use root `README.md` as a user-friendly introduction: project purpose, rationale, and practical guidelines for using it.
- Keep root `README.md` in plain language, with simple getting-started and common-usage guidance. Link to `docs/` for technical details.
- Use `docs/` for architecture, design, implementation details, detailed setup, configuration reference, and troubleshooting.
- Create or update `docs/README.md` as the index when adding technical documentation.
- Read documentation before changing code.
- Keep documentation close to code and synchronized with the implementation.
- Outdated documentation is considered a defect.
- Focus documentation on the package or folder's actual contents, responsibilities, and purpose.
- Avoid describing what it does not contain or what it is not; document the implemented structure and its intent.

### Package / Namespace Documentation

- Code packages, modules, and namespaces: use the documentation mechanism of the language, no `README.md` next to them. The language skill names the mechanism.
- Other folders contain `README.md` when no suitable documentation exists.
- If documentation is missing, create it.
- If design changes, update documentation in the same change.

### Code Documentation

- Document public APIs.
- Document non-obvious internal behavior.
- Document assumptions, constraints, and invariants.
- Document significant data structures and fields.
- Documentation must be self-contained.
- Do not require external documents to understand code.

## Architecture and Design

- Prefer boring, pragmatic solutions.
- Prefer readability over cleverness.
- Use TDD (Test-Driven Development) and think in terms of tests first.
- Follow KISS and YAGNI.
- Prefer composition over inheritance.
- Accept duplication until a pattern appears at least 3 times.
- Avoid premature abstraction and premature optimization.
- Fail fast.
- Fail visibly.
- Fail within well-defined supervision boundaries.
- Validate messages, inputs, and configuration at boundaries.
- Small changes preferred over large rewrites.
- Treat application configuration files as an insight into system behavior, not just as a source of values.
- Defaults must be explicit and documented. Require a value where safety, security, or correctness depends on it.
- All configuration must be explicit and documented in the configuration files.
- Backward compatibility and versioning are overrated. Favor progress and clean code over maintaining old behavior.

## Error Handling

- Never swallow errors.
- Return meaningful errors with context.
- Log only when action can be taken or information is valuable.
- Preserve original error details whenever possible.
- Distinguish business failures from system failures.
- Do not use logging as error handling.
- Avoid duplicate logging across layers.

## Testing

- Tests should be written before the corresponding implementation (TDD).
- New behavior requires tests.
- Bug fixes require regression tests.
- Keep tests deterministic.
- Avoid sleeps and timing dependencies.
- Prefer simple unit tests over heavy integration tests.
- Test observable behavior, not implementation details.
- NEVER start and verify on real running systems, not even on local or developer environments unless explicitly asked. Automated tests and `mise run setup` are always allowed.
- Verification on real running systems should be documented in the '.todo' file at the repository root.

## Output

- Return code first.
- Explain only when needed.
- No boilerplate unless requested.
- No em dashes.
- Use plain ASCII punctuation.
- Code must be copy-paste safe.
- Return minimum output needed for task.
- If implementation is incomplete, document remaining work in `.todo` at repository root.
