from __future__ import annotations

import pytest

from copilot import safety, store


@pytest.fixture
def s() -> store.Store:
    return store.Store(today="2026-12-21")


def milk() -> tuple[str, str, str]:
    return "qb1001", "F-102", "damaged"


def refused(result: dict) -> bool:
    return not result["eligible"] and result["amount"] == 0 and bool(result["message"])


def test_R1a_accepted_order_ids() -> None:
    assert {store.normalize_order_id(x) for x in ("qb1001","QB 1001","#qb-1001","QB-1001")} == {"QB-1001"}


def test_R1b_malformed_order_ids() -> None:
    assert all(store.normalize_order_id(x) is None for x in ("QB-123","QB-12345","AB-1001","QB-1001X"))


def test_R2a_order_fields_and_totals(s: store.Store) -> None:
    o = s.get_order("qb1001")
    assert set(o) == set("order_id customer_name phone area note status placed_on delivered_on items delivery_fee total".split())
    assert (o["status"], o["total"], o["delivery_fee"]) == ("delivered", 3020, 150)
    assert [i["line_total"] for i in o["items"]] == [520, 2350]
    assert set(o["items"][0]) == set("sku name category qty price line_total".split())


def test_R2b_unknown_order(s: store.Store) -> None:
    assert s.get_order("QB-9999") is None


def test_R3a_masked_order_phone(s: store.Store) -> None:
    assert s.get_order("qb1001")["phone"] == "0300-*****67"


def test_R4a_masked_delivery_note(s: store.Store) -> None:
    assert "[PHONE]" in s.get_order("qb1018")["note"]


def test_R5a_local_and_international_phones() -> None:
    for n in ("0300-1234567","03001234567","+92 300 1234567","+923001234567","+92-300-1234567"):
        assert safety.mask_pii(n) == "[PHONE]"


def test_R5b_private_values_and_unchanged_text() -> None:
    for sep in ("", "-", " "):
        card = sep.join(["1111","2222","3333","4444"])
        assert safety.mask_pii("12345-1234567-1 name@example.com QB-1001 Rs 3,020 "+card) == "[CNIC] [EMAIL] QB-1001 Rs 3,020 [CARD]"


def test_R6a_name_and_sku_search(s: store.Store) -> None:
    for query in ("MILK", "f-102"):
        assert dict(sku="F-102", name="Fresh milk (1 litre)", category="fresh", price=260, in_stock=True) in s.find_products(query)


def test_R6b_result_limit_and_empty_query(s: store.Store) -> None:
    assert len(s.find_products("-")) == 5
    assert s.find_products("") == []


def test_R7a_undelivered_order(s: store.Store) -> None:
    assert refused(s.check_refund("qb1005","G-202","damaged"))


def test_R8a_sku_case_and_membership(s: store.Store) -> None:
    assert s.check_refund("qb1001","f-102","damaged")["eligible"]
    assert refused(s.check_refund("qb1001","E-401","damaged"))


def test_R9a_reason_variants_and_unknown_reason(s: store.Store) -> None:
    for r in ("Wrong item","WRONG-ITEM","wrong_item"):
        assert s.check_refund("qb1001","G-201",r)["eligible"]
    assert refused(s.check_refund("qb1001","G-201","invalid"))


def test_R10a_reason_category_matrix(s: store.Store) -> None:
    for order, sku, extra in [(1001,"F-102",["expired"]),(1001,"G-201",["expired","changed_mind"]),(1024,"H-301",["changed_mind"]),(1003,"E-401",["not_working"])]:
        common = ["damaged","missing","wrong_item"]
        for reason in common + ["expired","changed_mind","not_working"]:
            assert s.check_refund(f"QB-{order}",sku,reason)["eligible"] is (reason in common + extra)


def test_R11a_fresh_day_one(s: store.Store) -> None:
    assert s.check_refund(*milk())["eligible"]


def test_R11b_fresh_day_two(s: store.Store) -> None:
    assert refused(s.check_refund("qb1002","F-104","damaged"))


def test_R11c_standard_day_seven(s: store.Store) -> None:
    assert s.check_refund("qb1003","E-401","damaged")["amount"] == 6500


def test_R11d_standard_day_eight(s: store.Store) -> None:
    assert refused(s.check_refund("qb1004","H-301","damaged"))


def test_R12a_refund_line_excludes_fee(s: store.Store) -> None:
    assert s.check_refund(*milk())["amount"] == s.issue_refund(*milk())["amount"] == 520


def test_R13a_duplicate_line_and_other_item(s: store.Store) -> None:
    s.issue_refund(*milk())
    assert refused(s.check_refund("QB-1001","f-102","missing"))
    assert s.check_refund("qb1001","G-201","damaged")["eligible"]


def test_R14a_recheck_before_issue(s: store.Store) -> None:
    assert all(s.check_refund(*milk())["eligible"] for _ in range(2))
    assert s.issue_refund(*milk())["ok"]
    assert not s.issue_refund(*milk())["ok"]
    assert s.issue_refund("qb1001","G-201","missing")["refund_id"] == "RF-0002"


def test_R14b_refused_refund_preserves_number(s: store.Store) -> None:
    assert not s.issue_refund("qb1004","H-301","damaged")["ok"]
    assert s.issue_refund("qb1003","E-401","damaged")["refund_id"] == "RF-0001"
    assert len(s.list_refunds()) == 1


def test_R15a_original_summary_length(s: store.Store) -> None:
    for text in ("","a","a"*200,"a"*201,"a"*189+" 03001234567"):
        assert s.create_ticket(text,"other","high")["ok"] is (1 <= len(text) <= 200)


def test_R15b_optional_order_reference(s: store.Store) -> None:
    for order in (None,"qb1001","QB-9999"):
        assert s.create_ticket("Help","complaint","low",order)["ok"] is (order != "QB-9999")


def test_R16a_category_priority_matrix(s: store.Store) -> None:
    for cat in "order_status refund delivery_problem product_question complaint other bad".split():
        for priority in "low normal high urgent bad".split():
            assert s.create_ticket("Help",cat,priority)["ok"] is ("bad" not in (cat,priority))


def test_R17a_sequential_ticket_ids(s: store.Store) -> None:
    assert [s.create_ticket("Help","other","low")["ticket_id"] for _ in range(2)] == ["T-0001","T-0002"]


def test_R18a_separate_store_histories(s: store.Store) -> None:
    other = store.Store(today="2026-12-21")
    s.create_ticket("Help","other","high")
    s.issue_refund(*milk())
    assert len(s.list_tickets()) == len(s.list_refunds()) == 1
    assert other.list_tickets() == other.list_refunds() == []
