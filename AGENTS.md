# python-dotenv coding guidelines

Read [PROJECT.md](PROJECT.md) for the module map and compatibility details. Use the task specification to identify intentional behavior changes. For adjacent cases, preserve existing public behavior at this checkout.

## Implementation

- Trace affected behavior through its public entry points. For a shared path, parser, loader or option change, check which library functions, CLI subcommands or IPython paths bypass the shared helper. Keep entry points consistent where they expose the same behavior.
- Keep parsing, interpolation, environment mutation, file writes and CLI formatting in their existing layers. Reuse the corresponding helpers when their contracts fit. Keep optional integrations out of the base import path.
- Preserve meaningful distinctions such as missing, bare and empty values, explicit versus inferred paths, and environment versus file precedence. Check ordering and the default mode when a change crosses layers.
- For grammar or file update changes, use parser bindings and source slices where applicable. Check quoting and escaping in both directions, multiline content, and the next statement after a relevant edge case.
- For file operations or diagnostics, preserve the caller-facing destination, the original useful exception, and platform behavior. Keep existing rewrite cleanup, permission and symlink semantics unless the task changes them.
- Match nearby Python and type annotation conventions, keep compatibility with Python 3.10, and keep the diff focused. Use the repository's Ruff configuration. Document intentional public behavior changes in the relevant API docstring or README section, and use `CHANGELOG.md` under Unreleased for a notable user-facing change.

## Tests and validation

- Add a focused test at the first public boundary that can observe the new behavior. Lower-level parser tests are appropriate for grammar details. Add an integration test when the contract also depends on wiring, exit status, environment or argument forwarding.
- For a bug fix, check that the new test catches the original bug when practical. Pick cases that distinguish the intended behavior from plausible wrong implementations, including an unchanged neighboring case. Use explicit expected values and avoid repeated cases that exercise the same failure.
- Use the existing `dotenv_path` or `tmp_path` fixtures for files and isolate environment changes with `monkeypatch` or the neighboring test style. Use the `cli` fixture for Click commands and the subprocess helpers in `tests/test_lib.py` for process behavior. Prefer `sys.executable` when invoking Python in a test. Avoid assumptions about Unix utilities, path rendering, permissions, or the developer's environment.
- From the repository root with the development environment active, run the relevant tests first, then these checks as the run budget permits. Use the configured tox lint environment when a full Python-version type-check matrix is needed. Report what ran and any failures or unavailable checks.

```sh
python -m pytest
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy --python-version 3.10 src tests
```
