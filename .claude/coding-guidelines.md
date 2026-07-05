# Coding Guidelines

- Python 3.12+, type hints everywhere, `ruff` for lint/format, `mypy` for types.
- Layout: business logic in `src/<package>/`, tests mirror that structure under `tests/`.
- Prefer composition over inheritance; keep functions small and pure where practical.
- No premature abstraction — duplicate a few lines before introducing a shared helper.
- Validate inputs only at system boundaries (API routes, CLI args, external calls).
- Log with the configured logger (`config/logging.yaml`), never `print` in library code.
