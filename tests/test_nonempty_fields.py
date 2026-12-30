"""Regressions for nonempty fields."""

import json
import unittest
from pathlib import Path

from fieldpresenceforge import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="nonempty_fields"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class NonemptyFieldsTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("nonempty_fields.report"))
        self.assertEqual(data, example())

    def test_empty_and_unexpected_fields(self):
        first, second = analyze(example(), ROOT)["details"]["outputs"]
        self.assertEqual(
            first["errors"], [{"path": "/items", "reason": "minItems", "limit": 1, "actual": 0}]
        )
        self.assertEqual(
            [(v["path"], v["reason"]) for v in second["errors"]],
            [("/items/0/note~1id", "unexpected"), ("/items/0/name", "minLength")],
        )

    def test_unicode_and_array_limits_are_inclusive(self):
        data = {
            "schema": {
                "type": "array",
                "maxItems": 1,
                "items": {"type": "string", "minLength": 1, "maxLength": 1},
            },
            "outputs": [{"id": "x", "value": ["🌊"]}],
        }
        self.assertTrue(analyze(data, ROOT)["ok"])
        data["outputs"][0]["value"] = ["e\u0301", " "]
        errors = analyze(data, ROOT)["details"]["outputs"][0]["errors"]
        self.assertEqual([v["reason"] for v in errors], ["maxItems", "maxLength"])

    def test_optional_missing_value_is_not_an_empty_string(self):
        data = {
            "schema": {
                "type": "object",
                "properties": {"note": {"type": "string", "minLength": 1}},
            },
            "outputs": [{"id": "x", "value": {"extra": True}}],
        }
        self.assertTrue(analyze(data, ROOT)["ok"])
        data["outputs"][0]["value"]["note"] = None
        self.assertEqual(analyze(data, ROOT)["summary"]["violations"], 1)

    def test_rejects_inconsistent_bounds_and_non_boolean_policy(self):
        for schema in [
            {"type": "string", "minLength": True},
            {"type": "string", "minLength": 2, "maxLength": 1},
            {"type": "string", "maxLength": -1},
            {"type": "object", "additionalProperties": {}},
        ]:
            with self.assertRaises(ValueError):
                analyze(dict(example(), schema=schema), ROOT)
