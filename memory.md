# Memory: pyexcel-text

Read alongside [AGENT.md](AGENT.md), including its existing changelog and version-bump rules. Some existing notes reference `pyexcel-io.yml`, `setup.cfg` and `pyexcel/` paths rather than this repository's `pyexcel_text.yml` and `pyexcel_text/`; verify the actual target before acting while preserving those instructions. Note that `changelog.yml` is not in the repository root listing; check before editing it.

## Purpose and registration
- `pyexcel_text` is a plugin for **pyexcel** (not pyexcel-io). It renders sheets and books as text formats and parses JSON/NDJSON input. It depends on pyexcel's own plugin API (`pyexcel.plugins.PyexcelPluginChain`, `pyexcel.renderer.Renderer`, `pyexcel.parser.AbstractParser`), not the pyexcel-io v2 API used by the format plugins.
- `pyexcel_text/__init__.py` registers through `PyexcelPluginChain`:
  - `textr.Tabulater` renderer for `html`, `simple`, `plain`, `grid`, `pipe`, `orgtbl`, `rst`, `mediawiki`, `latex`, `latex_booktabs` (stream type `string`).
  - `jsonr.Jsonifier` renderer for `json`.
  - `jsonp.JsonParser` parser for `json`.
  - `ndjsonp.NDJsonParser` parser for `ndjson`.
- Registration is what creates dot-notation attributes such as `sheet.json`, `sheet.rst` and `sheet.ndjson` in pyexcel (see pyexcel's `memory.md`). `pyexcel-htmlr` tests use this package for `sheet.html` output.

## Implementation and behavior
- `textr.py`: `Tabulater.render_sheet` calls `tabulate.tabulate` with `tablefmt` set to the file type and `floatfmt` set to `.15g`, because the default of tabulate rounds floats to 6 digits. A sheet with column names uses `headers='firstrow'`; a `SheetStream` is materialized and padded with pyexcel's `uniform`. When `write_title` is true, the output starts with `"<sheet name>:"`. Only `render_sheet` is implemented, so book rendering relies on the base `Renderer`.
- `jsonr.py`: `Jsonifier` renders a sheet as an array, records (column names only or row names only), or a dict of dicts (both), optionally wrapped as `{sheet.name: ...}` when `write_title` is true; books use `book.to_dict()`. Records from `to_records()` are materialized before serialization, including when returned as an iterator. Output uses `sort_keys=True`; datetimes serialize as `%Y-%m-%d %H:%M:%S.%f`, dates as `%Y-%m-%d`, and other unknown objects through `str()`.
- `jsonp.py`: `JsonParser` supports file, stream and content input. A list of lists is an array, a list of dicts is records, and a dict whose first value starts with a list is a book dict; a single title wrapping a list of records is read as a named sheet with the union of record keys unless custom_headers is specified (round-trip, sparse records and custom order covered in tests/test_misc.py). Other dicts are treated as column-oriented. Empty lists or dicts raise errors (`IndexError` or similar from `content[0]`/`keys[0]`), unknown shapes raise `ValueError`, and a `print(e)` is used on one error path. Delegates to pyexcel's `pydata` readers (`ArrayReader`, `RecordsReader`, `DictReader`, `BookDictSource`).
- `ndjsonp.py`: `NDJsonParser` reads newline-delimited JSON lazily. `detect_format` inspects the first line: list → array, dict with more than one key → records, one-key dict → flat dict (`FlatDictReader`). Pass `struct` (`A`, `R`, `D`) to avoid autodetection. With `on_demand=True` the file handle stays open and is registered for cleanup; otherwise rows are materialized. Decode errors raise `ValueError`.
- Single-sheet output only for ndjson; there is no ndjson renderer.

## Dependencies and tests
- Runtime requirements: `pyexcel>=0.5.0` and `tabulate>=0.7.4`. `setup.py` is an old hand-written style that still lists Python 2.6-3.6 classifiers and uses nose; these are stale and unlike newer sibling projects. Version in `pyexcel_text.yml` and `setup.py` is `0.2.7.1`.
- `tests/` (`test_io.py`, `test_presentation.py`, `test_jsonp.py`, `test_ndjsonp.py`, `test_misc.py`) use `unittest` with expected strings in `tests/fixtures.py` and data in `tests/fixtures/`. They write files such as `testfile.<fmt>` in the working directory. `tests/requirements.txt` lists nose and tooling but not pyexcel/tabulate (see `requirements.txt`).
- `test.sh` runs `nosetests` with coverage and doctests over `README.rst` and `pyexcel_text`. `Makefile`, `lint.sh` and `format.sh` provide other tooling. Since pyexcel's internal APIs (`pyexcel.internal`, `pyexcel.plugins.sources.pydata`) are imported directly, check compatibility with the installed pyexcel version when tests fail.

## Generation and maintenance
- `.moban.yml` imports shared pyexcel-mobans configuration with `pyexcel_text.yml` (`nodocs: true`). Explicit targets: `README.rst`, `setup.py`, `min_requirements.txt`, `LICENSE`, `MANIFEST.in`, `tests/requirements.txt`, `test.sh`, `test.bat` and `.gitignore`. Check `.moban.d/`, `.moban.yml` and inherited targets before editing these generated files. Existing version-bump exclusions in [AGENT.md](AGENT.md) still apply.
