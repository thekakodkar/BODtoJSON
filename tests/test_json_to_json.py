"""Tests for json_to_json (public JSON→JSON API)."""

import json

from BODtoJSON import apply_rules, json_to_json


def test_json_to_json_dict():
    rules = {"id": "orderId", "state": "status"}
    out = json_to_json({"orderId": "PO-1", "status": "Open"}, rules)
    assert out == {"id": "PO-1", "state": "Open"}


def test_json_to_json_list():
    rules = {"id": "orderId"}
    out = json_to_json([{"orderId": "A"}, {"orderId": "B"}], rules)
    assert out == [{"id": "A"}, {"id": "B"}]


def test_json_to_json_string_io():
    rules = {"id": "orderId"}
    raw = json.dumps({"orderId": "PO-9"})
    out = json_to_json(raw, rules, as_json=True)
    assert json.loads(out) == {"id": "PO-9"}


def test_json_to_json_bytes():
    rules = {"id": "orderId"}
    out = json_to_json(b'{"orderId": "Z"}', rules)
    assert out == {"id": "Z"}


def test_json_to_json_literal():
    rules = {"currency": {"literal": "EUR"}, "id": "orderId"}
    out = json_to_json({"orderId": "1"}, rules)
    assert out == {"currency": "EUR", "id": "1"}


def test_json_to_json_explicit_dollar_path():
    rules = {"id": "$orderId"}
    out = json_to_json({"orderId": "P"}, rules)
    assert out == {"id": "P"}


def test_apply_rules_still_merge_by_default():
    rules = {"x": "$a"}
    data = {"a": 10}
    out = apply_rules(data, rules)
    assert out["x"] == 10
    assert out["a"] == 10
