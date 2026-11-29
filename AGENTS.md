# python-dotenv contribution rules

- When changing observable behavior, add a regression test at the public entry point. For a CLI option, extend the pytest suite in `tests/test_cli.py` using its existing Click fixture. Assert exit status and the relevant output. Where there are multiple output modes, include cases that would fail if a mode bypassed the change, and include a case with the option omitted.
- When changing a public CLI option, document it in the README CLI section with a runnable example, and add a short entry under Unreleased in `CHANGELOG.md`.
- Apply a CLI option in the layer that owns it. Preserve existing library APIs and default behavior unless a requirement changes them.
- Run the focused tests, then run `python -m pytest`, `python -m ruff check src tests`, and `python -m ruff format --check src tests` as time permits. Report the checks you ran.
