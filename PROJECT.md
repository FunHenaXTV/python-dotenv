# python-dotenv project description

Snapshot: `4fbc6ff07215367ece731006855e732d1405992c`. The package reads application configuration from `.env` text and can load it into the process environment. The library supports Python 3.10+. The base install has no runtime dependencies. Click is an optional CLI dependency, and the IPython integration is imported on demand.

## Where behavior lives

| Area | Source | Tests |
| --- | --- | --- |
| Public imports and entry points | `src/dotenv/__init__.py`, `src/dotenv/__main__.py` | `tests/test_main.py`, `tests/test_cli.py` |
| Statement grammar and source tracking | `src/dotenv/parser.py` | `tests/test_parser.py` |
| Tokenizing and resolving variable references | `src/dotenv/variables.py` | `tests/test_variables.py`, `tests/test_main.py` |
| Loading, precedence, discovery, file updates | `src/dotenv/main.py` | `tests/test_main.py`, `tests/test_fifo_dotenv.py`, `tests/test_is_interactive.py`, `tests/test_zip_imports.py` |
| CLI and child process execution | `src/dotenv/cli.py` | `tests/test_cli.py`, with subprocess helpers in `tests/test_lib.py` |
| IPython `%dotenv` | `src/dotenv/ipython.py` | `tests/test_ipython.py` |

`README.md` documents user behavior. `docs/reference.md` exposes the API reference. `CHANGELOG.md` records user-visible decisions. `pyproject.toml`, `ruff.toml`, `tox.ini`, and `.github/workflows/test.yml` describe the supported environment and checks.

## Parsing and interpolation

- The parser produces `Binding` records containing a key, a value, the consumed source text and starting line, and an error flag. File updates also consume that source text. A binding may span multiple physical lines.
- An absent key is missing from the mapping. A bare `PORT` maps to `None`, and `PORT=` maps to an empty string. Leading BOMs, comments, optional `export`, quoting, escapes and multiline quoted values have existing behavior covered in the parser tests. Whitespace before an inline `#` can affect whether it is part of an unquoted value.
- Invalid statements produce error bindings. Ordinary library reads warn and continue. Recovery must leave subsequent statements and position tracking usable, including with CRLF input.
- `DotEnv.dict()` parses once per instance and caches even an empty result. With interpolation enabled, references can see the process environment and previously parsed assignments. The file wins for `dotenv_values()` and `load_dotenv(override=True)`. The process environment wins for `load_dotenv(override=False)`. The final mapping uses the last binding for repeated keys. Use the snapshot tests and implementation for exact edge behavior.

## Loading and discovery

- `dotenv_values()` returns a mapping without changing `os.environ`. `load_dotenv()` defaults to keeping existing environment values. It skips assignments for bare keys and accepts empty strings. At this snapshot its Boolean return tracks whether the parsed mapping was nonempty, except that disabled loading returns `False`. A nonempty mapping can yield zero assignments.
- When neither a path nor a stream is supplied, the two loading APIs call `find_dotenv()`. An available file or supported Unix FIFO takes precedence over a supplied stream. If no usable path is available, a supplied text stream is used. Otherwise the ordinary read behaves as empty input, with an informational message when verbose.
- Discovery walks toward the root starting from the calling file's directory in ordinary scripts, and from the working directory in interactive, debugger, frozen, or explicit `usecwd` modes. The CLI's default path is instead `.env` in the current directory. `%dotenv` uses discovery from the working directory.
- Supported path entry points expand a leading `~`. Library path parameters that accept `PathLike` should continue to handle both strings and path objects. `PYTHON_DOTENV_DISABLED` disables `load_dotenv()` even with an explicit path or stream, using the truth values implemented in `_load_dotenv_disabled()`.

## File updates and CLI

- `set_key()` and `unset_key()` use `rewrite()` to stage changes in the destination directory before replacing the file. They preserve unrelated binding source slices and retain the original mode of regular files. By default, replacing a symlink path replaces the link entry and leaves the target untouched. The Python API can opt into updating the target with `follow_symlinks=True`. Keep quoting and escaping compatible with the parser so a written value round-trips and the next binding still parses.
- During rewrite failures, preserve the original exception and meaningful destination path. Cleanup retries for Windows read-only temporary files and logs a warning if cleanup still fails. The CLI turns write errors into concise diagnostics and exit code 2.
- The CLI exposes `list`, `get`, `set`, `unset`, and `run`. For `get`, an empty string succeeds, and a missing or bare key exits with code 1. Match the existing command's output, diagnostics and exit status when changing shared plumbing.
- `dotenv run` passes arguments through to the requested program and overlays configuration on an inherited child environment. It defaults to overriding existing values. With `--no-override`, the existing environment takes precedence both during expansion and when constructing the child environment. Unix uses process replacement. Windows uses a subprocess, resolves the executable with the child environment's PATH, and propagates the child's exit status. On Windows, `.env` names that differ only by case from inherited ones replace them, because environment names are case-insensitive there; POSIX keeps names case-sensitive.
