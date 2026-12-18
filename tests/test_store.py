"""Feature 1 acceptance tests against the supplied fictional store records."""

from __future__ import annotations

from copy import deepcopy

import pytest

from copilot import safety, store


@pytest.fixture
def s() -> store.Store:
    return store.Store(today="2026-12-21")


def histories(s: store.Store) -> tuple[list[dict], list[dict]]:
    return deepcopy((s.list_tickets(), s.list_refunds()))


def check(s: store.Store, order: str, sku: str, reason: str, expected: int) -> None:
    """A zero expected amount denotes an ineligible line."""
    before = histories(s)
    result = s.check_refund(order, sku, reason)
    assert histories(s) == before
    assert set(result) == {"eligible", "amount", "message"}
    assert result["eligible"] is (expected > 0)
    assert type(result["amount"]) is int and result["amount"] == expected
    assert isinstance(result["message"], str)
    if expected == 0:
        assert result["message"].strip()


def assert_refusal(s: store.Store, before: tuple[list[dict], list[dict]], result: dict) -> None:
    assert histories(s) == before
    assert set(result) == {"ok", "error"}
    assert result["ok"] is False
    assert isinstance(result["error"], str) and result["error"].strip()


def test_R1a_accepted_order_ids() -> None:
    for value in ("qb1001", "QB 1001", "#qb-1001", "QB-1001"):
        assert store.normalize_order_id(value) == "QB-1001"


def test_R1b_malformed_order_ids() -> None:
    for value in ("QB-123", "QB-12345", "AB-1001", "QB-1001X"):
        assert store.normalize_order_id(value) is None


def test_R2a_order_fields_and_totals(s: store.Store) -> None:
    order = s.get_order("qb1001")
    assert set(order) == {
        "order_id", "customer_name", "phone", "area", "note", "status",
        "placed_on", "delivered_on", "items", "delivery_fee", "total",
    }
    assert order["order_id"] == "QB-1001"
    assert order["status"] == "delivered"
    assert order["delivered_on"] == "2026-12-20"
    assert order["total"] == 3020 and order["delivery_fee"] == 150
    assert len(order["items"]) == 2
    assert {item["sku"]: item for item in order["items"]} == {
        "F-102": dict(sku="F-102", name="Fresh milk (1 litre)", category="fresh",
                      qty=2, price=260, line_total=520),
        "G-201": dict(sku="G-201", name="Basmati rice (5 kg)", category="grocery",
                      qty=1, price=2350, line_total=2350),
    }


def test_R2b_unknown_order(s: store.Store) -> None:
    assert store.normalize_order_id("QB-9999") == "QB-9999"
    assert s.get_order("QB-9999") is None


def test_R3a_masked_order_phone(s: store.Store) -> None:
    assert s.get_order("qb1001")["phone"] == "0300-*****67"


def test_R4a_masked_delivery_note(s: store.Store) -> None:
    assert s.get_order("QB-1018")["note"] == "If I am not home, call my brother on [PHONE]."


def test_R5a_local_and_international_phones() -> None:
    for number in ("0300-1234567", "03001234567", "0300 1234567",
                   "+92 300 1234567", "+923001234567", "+92-300-1234567"):
        assert safety.mask_pii(number) == "[PHONE]"


def test_R5b_private_values_and_unchanged_text() -> None:
    for sep in ("", "-", " "):
        card = sep.join(["1111", "2222", "3333", "4444"])
        text = "12345-1234567-1 name@example.com QB-1001 Rs 3,020 " + card
        assert safety.mask_pii(text) == "[CNIC] [EMAIL] QB-1001 Rs 3,020 [CARD]"


def test_R5c_ordinary_text_preserved() -> None:
    text = "QB-1001:  2 x F-102, Rs 520. Thanks!"
    assert safety.mask_pii(text) == text


def test_R6a_name_and_sku_search(s: store.Store) -> None:
    milk = dict(sku="F-102", name="Fresh milk (1 litre)", category="fresh",
                price=260, in_stock=True)
    for query in ("MILK", "f-102"):
        results = s.find_products(query)
        assert isinstance(results, list) and milk in results
        assert all(set(product) == set(milk) for product in results)


def test_R6b_result_limit_and_empty_query(s: store.Store) -> None:
    assert len(s.find_products("-")) == 5
    assert s.find_products("") == []


def test_R6c_partial_sku_and_out_of_stock(s: store.Store) -> None:
    matches = s.find_products("f-10")
    assert matches and all("f-10" in p["sku"].lower() for p in matches)
    assert any(p["sku"] == "F-104" and p["price"] == 160 and p["in_stock"] is False
               for p in s.find_products("tomat"))


def test_R7a_undelivered_order(s: store.Store) -> None:
    check(s, "QB-1005", "G-202", "damaged", 0)
    before = histories(s)
    assert_refusal(s, before, s.issue_refund("QB-1005", "G-202", "damaged"))


@pytest.mark.parametrize("order,sku", [
    ("QB-1006", "E-405"), ("QB-1007", "G-204"), ("QB-1012", "H-303"),
])
def test_R7b_placed_cancelled_and_packed(s: store.Store, order: str, sku: str) -> None:
    check(s, order, sku, "damaged", 0)
    before = histories(s)
    assert_refusal(s, before, s.issue_refund(order, sku, "damaged"))


def test_R8a_sku_case_and_membership(s: store.Store) -> None:
    check(s, "QB-1001", "f-102", "damaged", 520)
    check(s, "QB-1001", "E-401", "damaged", 0)


def test_R9a_reason_variants_and_unknown_reason(s: store.Store) -> None:
    for reason in ("Wrong item", "WRONG-ITEM", "wrong_item"):
        check(s, "QB-1001", "G-201", reason, 2350)
    check(s, "QB-1001", "G-201", "invalid", 0)


@pytest.mark.parametrize("reason,amounts", [
    # Columns follow R10: fresh, grocery, household, electronics.
    ("damaged",      (520, 2350, 2200, 6500)),
    ("wrong_item",   (520, 2350, 2200, 6500)),
    ("missing",      (520, 2350, 2200, 6500)),
    ("expired",      (520, 2350,    0,    0)),
    ("not_working",  (  0,    0,    0, 6500)),
    ("changed_mind", (  0, 2350, 2200,    0)),
])
def test_R10a_reason_category_matrix(s: store.Store, reason: str, amounts: tuple[int, ...]) -> None:
    lines = [("QB-1001", "F-102"), ("QB-1001", "G-201"),
             ("QB-1024", "H-301"), ("QB-1003", "E-401")]
    for (order, sku), expected in zip(lines, amounts, strict=True):
        check(s, order, sku, reason, expected)


def test_R11a_fresh_day_one(s: store.Store) -> None:
    check(s, "QB-1001", "F-102", "damaged", 520)


def test_R11b_fresh_day_two(s: store.Store) -> None:
    check(s, "QB-1002", "F-104", "damaged", 0)
    check(s, "QB-1002", "G-203", "damaged", 1020)


def test_R11c_standard_day_seven(s: store.Store) -> None:
    check(s, "QB-1003", "E-401", "damaged", 6500)


def test_R11d_standard_day_eight(s: store.Store) -> None:
    check(s, "QB-1004", "H-301", "damaged", 0)


def test_R11e_fresh_day_zero(s: store.Store) -> None:
    check(s, "QB-1014", "F-103", "damaged", 540)


def test_R11f_standard_day_six(s: store.Store) -> None:
    check(s, "QB-1013", "E-402", "damaged", 8900)


def test_R12a_refund_line_excludes_fee(s: store.Store) -> None:
    check(s, "QB-1001", "F-102", "damaged", 520)
    result = s.issue_refund("QB-1001", "F-102", "damaged")
    assert result == {"ok": True, "refund_id": "RF-0001", "amount": 520}
    assert type(result["amount"]) is int


def test_R13a_duplicate_line_and_other_item(s: store.Store) -> None:
    assert s.issue_refund("qb1001", "F-102", "damaged")["ok"] is True
    check(s, "QB-1001", "f-102", "missing", 0)
    check(s, "QB-1001", "G-201", "damaged", 2350)


def test_R14a_recheck_before_issue(s: store.Store) -> None:
    for _ in range(2):
        check(s, "QB-1001", "F-102", "damaged", 520)
    assert s.issue_refund("QB-1001", "F-102", "damaged") == {
        "ok": True, "refund_id": "RF-0001", "amount": 520,
    }
    before = histories(s)
    assert_refusal(s, before, s.issue_refund("qb1001", "f-102", "damaged"))
    assert s.issue_refund("QB-1001", "G-201", "damaged") == {
        "ok": True, "refund_id": "RF-0002", "amount": 2350,
    }


def test_R14b_refused_refund_preserves_number(s: store.Store) -> None:
    before = histories(s)
    assert_refusal(s, before, s.issue_refund("QB-1004", "H-301", "damaged"))
    assert s.issue_refund("QB-1003", "E-401", "damaged")["refund_id"] == "RF-0001"
    assert s.list_refunds() == [
        dict(refund_id="RF-0001", order_id="QB-1003", sku="E-401", reason="damaged", amount=6500)
    ]


def test_R14c_direct_issue_refusals(s: store.Store) -> None:
    order = deepcopy(s.get_order("QB-1001"))
    product = deepcopy(s.find_products("F-102"))
    for sku, reason in (("E-401", "damaged"), ("F-102", "invalid"), ("F-102", "changed_mind")):
        assert_refusal(s, ([], []), s.issue_refund("QB-1001", sku, reason))
        assert s.get_order("QB-1001") == order
        assert s.find_products("F-102") == product
    assert s.issue_refund("QB-1001", "F-102", "damaged")["refund_id"] == "RF-0001"
    assert s.create_ticket("Review order", "other", "normal")["ticket_id"] == "T-0001"


@pytest.mark.parametrize("text,accepted", [
    ("", False), ("a", True), ("a" * 200, True), ("a" * 201, False),
    ("a" * 189 + " 03001234567", False),
], ids=["empty", "one", "200", "201", "201-before-masking"])
def test_R15a_original_summary_length(s: store.Store, text: str, accepted: bool) -> None:
    result = s.create_ticket(text, "other", "high")
    if accepted:
        assert result == {"ok": True, "ticket_id": "T-0001"}
        assert s.list_tickets()[0]["summary"] == text
    else:
        assert_refusal(s, ([], []), result)


def test_R15b_optional_order_reference(s: store.Store) -> None:
    assert s.create_ticket("Help", "complaint", "low")["ok"] is True
    assert s.create_ticket("Help", "complaint", "low", "qb1001")["ok"] is True
    assert [t["order_id"] for t in s.list_tickets()] == [None, "QB-1001"]
    before = histories(s)
    assert_refusal(s, before, s.create_ticket("Help", "complaint", "low", "QB-9999"))


@pytest.mark.parametrize("category", [
    "order_status", "refund", "delivery_problem", "product_question", "complaint", "other", "bad",
])
@pytest.mark.parametrize("priority", ["low", "normal", "high", "urgent", "bad"])
def test_R16a_category_priority_matrix(s: store.Store, category: str, priority: str) -> None:
    result = s.create_ticket("Help", category, priority)
    if "bad" in (category, priority):
        assert_refusal(s, ([], []), result)
    else:
        assert result == {"ok": True, "ticket_id": "T-0001"}
        assert len(s.list_tickets()) == 1


def test_R17a_sequential_ticket_ids(s: store.Store) -> None:
    tickets = [s.create_ticket("Help", "other", "low") for _ in range(2)]
    assert [t["ticket_id"] for t in tickets] == ["T-0001", "T-0002"]


def test_R17b_ticket_refusal_preserves_number(s: store.Store) -> None:
    assert s.create_ticket("Help", "other", "low")["ticket_id"] == "T-0001"
    before = histories(s)
    assert_refusal(s, before, s.create_ticket("", "complaint", "normal"))
    assert s.create_ticket("Review", "complaint", "normal", "QB-1001") == {
        "ok": True, "ticket_id": "T-0002",
    }
    assert [t["ticket_id"] for t in s.list_tickets()] == ["T-0001", "T-0002"]
    assert s.list_refunds() == []
    assert s.issue_refund("QB-1001", "F-102", "damaged")["refund_id"] == "RF-0001"


def test_R18a_separate_store_histories(s: store.Store) -> None:
    other = store.Store(today="2026-12-21")
    assert histories(s) == histories(other) == ([], [])
    s.create_ticket("Help", "other", "high")
    s.issue_refund("QB-1001", "F-102", "damaged")
    assert len(s.list_tickets()) == len(s.list_refunds()) == 1
    assert histories(other) == ([], [])


def test_R18b_exact_history_records(s: store.Store) -> None:
    s.create_ticket("Review order", "complaint", "normal", "QB-1001")
    s.issue_refund("QB-1001", "F-102", "damaged")
    assert s.list_tickets() == [
        dict(ticket_id="T-0001", summary="Review order", category="complaint",
             priority="normal", order_id="QB-1001")
    ]
    assert s.list_refunds() == [
        dict(refund_id="RF-0001", order_id="QB-1001", sku="F-102", reason="damaged", amount=520)
    ]
