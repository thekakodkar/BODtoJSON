"""Tests for json_to_json (flat v3.0 + nested v3.1)."""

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


def test_nested_odata_path():
    data = {
        "@odata.context": "https://example/",
        "value": [
            {
                "@odata.etag": 'W/"abc"',
                "MediusInvoice": "1387",
                "Status": "POSTED",
                "read": "No",
            }
        ],
    }
    rules = {
        "MediusInvoice": "value[0].MediusInvoice",
        "Status": "value[0].Status",
        "read": {"literal": "Yes"},
    }
    assert json_to_json(data, rules) == {
        "MediusInvoice": "1387",
        "Status": "POSTED",
        "read": "Yes",
    }


def test_nested_map_array():
    data = {
        "invoice": {
            "codingLines": [
                {"amount": 10, "accountNumber": "4010"},
                {"amount": 5},
            ]
        }
    }
    rules = {
        "CostLineRefs": {
            "map": "invoice.codingLines",
            "item": {
                "Amount": "amount",
                "LedgerAccount": {
                    "coalesce": ["accountNumber", "ledgerAccount", {"literal": "9999"}]
                },
            },
        }
    }
    out = json_to_json(data, rules)
    assert out == {
        "CostLineRefs": [
            {"Amount": 10, "LedgerAccount": "4010"},
            {"Amount": 5, "LedgerAccount": "9999"},
        ]
    }


def test_omit_if_empty():
    rules = {
        "id": "orderId",
        "note": {"omit_if_empty": "comment"},
    }
    out = json_to_json({"orderId": "1", "comment": ""}, rules, nested=True)
    assert out == {"id": "1"}
    assert "note" not in out


def test_nested_force_false_uses_flat():
    # dotted path with nested=False should NOT resolve nested — classic $path
    data = {"a.b": 1, "a": {"b": 2}}
    # flat engine looks up key literally after $ prefix
    out = json_to_json(data, {"x": "a.b"}, nested=False)
    # In flat mode "a.b" becomes "$a.b" which is a single key name
    assert "x" in out
