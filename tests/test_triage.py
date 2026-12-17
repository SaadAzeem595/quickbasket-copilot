from pathlib import Path

from copilot import triage
from tests.fakes import FakeChatModel


def ticket() -> triage.TicketTriage:
    return triage.TicketTriage(category="order_status", priority="low",
        language="roman_urdu", summary="Delivery", needs_human=False)


def test_R19a_structured() -> None:
    model = FakeChatModel(responses=[ticket()])
    result = triage.triage_message("Mera order QB 1017 abhi tak nahi aaya", model)
    assert model.call_count == 1 and result.order_id == "QB-1017"
    assert result.category == "order_status" and result.language == "roman_urdu"


def test_R20a_order() -> None:
    assert triage.apply_priority_rules(ticket(),"no reference").order_id is None
    assert triage.apply_priority_rules(ticket(),"#qb1017").order_id == "QB-1017"


def test_R21a_safety() -> None:
    original = ticket()
    for word in ("SMOKE","shock","aag","ulti","sparks","bimaar"):
        result = triage.apply_priority_rules(original, word)
        assert result.priority == "urgent" and result.needs_human
    assert original.priority == "low"


def test_R21b_near_match() -> None:
    assert triage.apply_priority_rules(ticket(), "shocked").priority == "low"


def test_R22a_legal() -> None:
    result = triage.apply_priority_rules(ticket(),"lawyer")
    assert result.needs_human and result.priority == "high"
    assert triage.apply_priority_rules(ticket(),"fire and police").priority == "urgent"


def test_R23a_summary() -> None:
    t = ticket()
    t.summary = "first\n" + "x"*130
    result = triage.apply_priority_rules(t,"help")
    assert len(result.summary) == 120 and "\n" not in result.summary


def test_R19b_case_score(tmp_path: Path) -> None:
    from evals.run_evals import run_case
    model = FakeChatModel(responses=["OK", ticket()])
    case = {"id":"example", "message":"QB 1017", "categories":["order_status"], "first_tools":["none"]}
    assert run_case(case, model, tmp_path/"eval")["triage_passed"]
