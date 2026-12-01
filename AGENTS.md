# python-dotenv contribution rules

Read `PROJECT.md` before changing behavior. It maps each area to its source and tests and records the behavior that must keep working.

## Setup

- Activate `.venv` (or prefix commands with `PATH=.venv/bin:$PATH`) before running anything. The subprocess tests call the `dotenv` executable from `PATH`, so it must be this checkout's editable install.
- This repository is a fork. Pull requests go to `main` of `FunHenaXTV/python-dotenv` (`gh pr create --repo FunHenaXTV/python-dotenv`). Never push to, or open pull requests or issues on, `theskumar/python-dotenv`.

## Tests

- When changing observable behavior, add a regression test at the public entry point. Assert exit status and the relevant output. Where there are multiple output modes, include cases that would fail if a mode bypassed the change, and include a case with the option omitted.
- CLI commands `list`, `get`, `set` and `unset`: extend `tests/test_cli.py` using the `cli` fixture from `tests/conftest.py`.
- `dotenv run` and the default `.env` path: use `run_dotenv` and `check_process` from `tests/test_lib.py`. `CliRunner` can't cover them, because `run` replaces the process on Unix and the default path is computed at import time.
- Parser changes: extend the parametrized cases in `tests/test_parser.py`.
- Tests use `tmp_path` and `monkeypatch` or `mock.patch.dict(os.environ, ...)`. Never touch the real home directory or leave environment changes behind.
- Guard platform-specific tests with `pytest.mark.skipif(..., reason=...)`.

## Documentation

- Public CLI option: document it in the README "Command-line Interface" section with a runnable example.
- Public API: update the docstring, which is the API reference published through `docs/reference.md`, and the matching README section.
- File format: update the README "File format" section.
- Any user-visible change: add a short entry under the matching heading of Unreleased in `CHANGELOG.md`.
- Link upstream issues by full URL. A bare `#123` resolves against this fork's numbering.
- If a change makes a statement in `PROJECT.md` untrue, update it in the same pull request.

## Constraints

- Apply a CLI option in the layer that owns it. Preserve existing library APIs and default behavior unless a requirement changes them.
- New parameters are optional, added at the end, and keep today's defaults. Don't change return types.
- Code must run on Python 3.10 and on Windows, PyPy and free-threaded builds.
- No new runtime dependencies. `click` may only be imported in `src/dotenv/cli.py`; the library must import without it.
- Library code reports through the module `logger`, never `print`. Never log values from a `.env` file, only keys, paths and line numbers.
- CLI exit codes: 1 for "not found" or "nothing done", 2 for file and usage errors. Errors go to stderr.

## Scope

- Make the smallest change that satisfies the requirement. No drive-by refactors or reformatting of untouched code.
- Don't edit `src/dotenv/version.py`, `.bumpversion.cfg`, `RELEASING.md`, `.github/workflows/` or the tox matrix unless the task is about them.
- If the requirement is ambiguous or asks for a breaking change, pick the backward-compatible opt-in and state the assumption in the pull request description.

## Checks

Run the focused tests first, then all of these before opening a pull request:

- `python -m pytest`
- `python -m ruff check src tests`
- `python -m ruff format --check src tests`
- `tox -e lint`, which adds the mypy runs CI uses for Python 3.10 to 3.15

## Pull request description

State what changed with the behavior before and after, the upstream issue URL, and the checks you ran.
