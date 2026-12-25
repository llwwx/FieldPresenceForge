# FieldPresenceForge

**Inventory missing required fields across nested structured responses.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Traverse a curated JSON Schema subset (object required/properties, array items, primitive types). Report required-path inventory and precise JSON Pointer witnesses for absent fields and wrong types, including array indices.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
fieldpresenceforge examples/clean.json
fieldpresenceforge examples/flagged.json --json
```

Or run without installing: `python fieldpresenceforge.py examples/clean.json`.

## Input contract

schema: explicit type object/array/string/number/integer/boolean/null with properties, required, items as applicable; outputs [{id,value}]; unsupported schema keywords rejected, nesting <=40. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from fieldpresenceforge import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
outputs: 1
required_patterns: 2
violations: 0
exit: 0
```
### Flagged fixture

```text
outputs: 1
required_patterns: 2
violations: 2
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Subset only: no refs, composition, patterns, extraProperties constraints or conditional validation. JSON Schema integer accepts numerically integral finite numbers. Use a full validator for production schema semantics.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

See the official explanations of [required object fields](https://json-schema.org/understanding-json-schema/reference/object) and [array items](https://json-schema.org/understanding-json-schema/reference/array). Full JSON Schema validators provide substantially broader semantics; this tool deliberately focuses on missing-field path witnesses.
