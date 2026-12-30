"""Inventory missing required fields across nested structured responses."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "FieldPresenceForge"
TAGLINE = "Inventory missing required fields across nested structured responses."


_LENGTH_KEYS = {"array": ("minItems", "maxItems"), "string": ("minLength", "maxLength")}


def _length_contract(spec, kind):
    lower, upper = _LENGTH_KEYS[kind]
    for name in (lower, upper):
        if name in spec and (type(spec[name]) is not int or spec[name] < 0):
            raise ValueError(f"{name} must be a nonnegative integer")
    if upper in spec and spec.get(lower, 0) > spec[upper]:
        raise ValueError(f"{lower} exceeds {upper}")
    return {lower, upper}


def _length_errors(spec, value, path):
    low, high = _LENGTH_KEYS[spec["type"]]
    for key, invalid in (
        (low, len(value) < spec.get(low, 0)),
        (high, len(value) > spec.get(high, len(value))),
    ):
        if invalid:
            yield {"path": path, "reason": key, "limit": spec[key], "actual": len(value)}


def analyze(data, base_dir):
    kinds = ("object", "array", "string", "number", "integer", "boolean", "null")

    def pointer(path, x):
        return path + "/" + str(x).replace("~", "~0").replace("/", "~1")

    required = []

    def schema(s, path, depth):
        if depth > 40 or not isinstance(s, dict) or s.get("type") not in kinds:
            raise ValueError("unsupported schema")
        kind = s["type"]
        allowed = {"type"}
        if kind == "object":
            allowed |= {"properties", "required", "additionalProperties"}
            if not isinstance(s.get("additionalProperties", True), bool):
                raise ValueError("only boolean additionalProperties is supported")
        if kind in _LENGTH_KEYS:
            allowed.update(_length_contract(s, kind))
        if kind == "array":
            allowed.add("items")
        if s.keys() - allowed:
            raise ValueError("unsupported schema keyword")
        if kind == "object":
            p = s.get("properties", {})
            rr = s.get("required", [])
            if (
                not isinstance(p, dict)
                or not isinstance(rr, list)
                or any(not isinstance(k, str) or k not in p for k in rr)
                or len(set(rr)) != len(rr)
            ):
                raise ValueError("invalid required declaration")
            for k in sorted(rr):
                required.append(pointer(path, k))
            for k, v in sorted(p.items()):
                schema(v, pointer(path, k), depth + 1)
        if kind == "array":
            schema(s["items"], pointer(path, "*"), depth + 1)

    def valid(v, k):
        if k == "object":
            return isinstance(v, dict)
        if k == "array":
            return isinstance(v, list)
        if k == "string":
            return isinstance(v, str)
        if k == "boolean":
            return isinstance(v, bool)
        if k == "null":
            return v is None
        n = not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v)
        return n and (k == "number" or int(v) == v)

    def visit(s, v, path, errors):
        k = s["type"]
        if not valid(v, k):
            errors.append({"path": path, "reason": "type", "expected": k})
            return
        if k in _LENGTH_KEYS:
            errors.extend(_length_errors(s, v, path))
        if k == "object":
            if not s.get("additionalProperties", True):
                for field in sorted(v.keys() - s.get("properties", {}).keys()):
                    errors.append({"path": pointer(path, field), "reason": "unexpected"})
            for field in sorted(s.get("required", [])):
                if field not in v:
                    errors.append({"path": pointer(path, field), "reason": "missing"})
            for field, sub in sorted(s.get("properties", {}).items()):
                if field in v:
                    visit(sub, v[field], pointer(path, field), errors)
        if k == "array":
            for i, item in enumerate(v):
                visit(s["items"], item, pointer(path, i), errors)

    s = data["schema"]
    schema(s, "", 0)
    out = []
    seen = set()
    bad = 0
    for r in rows(data, "outputs"):
        k = r["id"]
        if not isinstance(k, str) or not k or k in seen:
            raise ValueError("invalid output ID")
        seen.add(k)
        errors = []
        visit(s, r["value"], "", errors)
        bad += len(errors)
        out.append({"id": k, "errors": errors})
    if not out:
        raise ValueError("need outputs")
    return report(
        not bad,
        {"outputs": len(out), "required_patterns": len(required), "violations": bad},
        {"required_paths": sorted(required), "outputs": out},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
