<div align="center">

<img src="assets/banner.svg" alt="FieldPresenceForge · Three errors across two responses with JSON Pointer locations" width="100%">

**Find missing keys, empty arrays, empty strings and unexpected fields in nested JSON outputs using precise JSON Pointers.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/FieldPresenceForge/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

A key can exist while its value carries no content. Require an item, check its name length and reject misspelled keys where the schema closes the object.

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

<img src="assets/demo.svg" alt="nonempty_fields.json · FieldPresenceForge terminal output and exit 1" width="100%">

## Why FieldPresenceForge?

- A nested item lacks a name.
- Null replaces a required string.
- A list element violates its declared type.

<img src="assets/concept.svg" alt="Three errors across two responses with JSON Pointer locations" width="100%">

The slash in `note/id` is part of a **single key**. The report encodes it as `note~1id` so the pointer still identifies the unexpected property inside item zero.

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

## How it works

Inventory the required paths in the schema, using `*` for array items. Each output gets its own errors for missing fields, wrong types or failed constraints. Error paths use JSON Pointer escaping and concrete array indices.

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

Each `schema` node needs an explicit `type` of `object`, `array`, `string`, `number`, `integer`, `boolean` or `null`. Objects may list unique `required` names declared in `properties`. Arrays need `items`. Schema depth is limited to 40 below the root. The nonempty `outputs` list pairs unique nonempty string `id` values with a JSON `value`.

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

Finite numbers with no fractional part, including `1.0`, satisfy `integer`. Booleans do not. Only boolean `additionalProperties` is supported. Unsupported keywords are rejected. Use a full validator for references, composition, patterns or conditional rules.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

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
