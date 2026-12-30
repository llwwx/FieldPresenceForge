<div align="center">

<img src="assets/banner.svg" alt="FieldPresenceForge · Inventory missing required fields across nested structured responses." width="100%">

**Inventory missing required fields across nested structured responses.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/FieldPresenceForge/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## One minute · A required array can still be empty

The response `{"items":[]}` contains every required top-level field. Set `"minItems":1` on `items` and `"minLength":1` on each name to require useful content.

Run from the checkout with Python 3.11+. No install needed.

```bash
python fieldpresenceforge.py examples/nonempty_fields.json --json
```

[Input](examples/nonempty_fields.json) · [Full report](examples/nonempty_fields.report.json) · Exit `1` · `details.outputs[0].errors`

```json
[{"path": "/items", "reason": "minItems", "limit": 1, "actual": 0}]
```

Array `minItems` and `maxItems` count entries. String `minLength` and `maxLength` count Unicode code points, including whitespace. Bounds are inclusive nonnegative integers. Set `additionalProperties:false` on an object to flag undeclared keys. Additional properties are allowed by default. Only boolean forms are supported. Paths refer to the original data, with escaped field names.

## Why FieldPresenceForge?

- A nested item lacks a name.
- Null replaces a required string.
- A list element violates its declared type.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · violations" width="100%">

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python fieldpresenceforge.py examples/clean.json
python -m pip install .
fieldpresenceforge examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
fieldpresenceforge examples/flagged.json
```

<img src="assets/demo.svg" alt="FieldPresenceForge terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Traverse a curated JSON Schema subset (object required/properties, array items, primitive types). Report required-path inventory and precise JSON Pointer witnesses for absent fields and wrong types, including array indices.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from fieldpresenceforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["outputs"][0]["value"]["items"][0] = {}
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "outputs": 1,
  "required_patterns": 2,
  "violations": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
fieldpresenceforge examples/clean.json --json > report.json
```

## Input and output

schema: explicit type object/array/string/number/integer/boolean/null with properties, required, items as applicable; outputs [{id,value}]; unsupported schema keywords rejected, nesting <=40.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `schema` | object (3) | object (3) |
| `outputs` | array (1) | array (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `outputs` | `1` | `1` |
| `required_patterns` | `2` | `2` |
| `violations` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
fieldpresenceforge [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Subset only: no refs, composition, patterns, extraProperties constraints or conditional validation. JSON Schema integer accepts numerically integral finite numbers. Use a full validator for production schema semantics.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
