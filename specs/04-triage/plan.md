# Plan: Ticket triage

- Spec: [Feature scope](spec.md)

## 1. Approach

Read the text once with structured output. Apply deterministic priority overrides on a copy. Test each class of override with the fake model.

## 2. Files

copilot/triage.py defines TicketTriage, apply_priority_rules and triage_message. copilot/cli.py exposes triage. evals/run_evals.py checks accepted categories.

## 3. Data

Use a Pydantic record with the six section 4 fields and explicit category, language and priority choices.

## 4. Functions

triage_message(text, model) invokes structured output once. apply_priority_rules(triage, text) returns the revised copy.

## 5. Screens

Print the classification as JSON from the triage command.

## 6. Test plan

| Test name | Checks criterion | Test file |
|---|---|---|
| test_R19a_structured | R19-a | tests/test_triage.py |
| test_R20a_order | R20-a | tests/test_triage.py |
| test_R21a_safety | R21-a | tests/test_triage.py |
| test_R22a_legal | R22-a | tests/test_triage.py |
| test_R23a_summary | R23-a | tests/test_triage.py |

| test_R21b_near_match | R21-b | tests/test_triage.py |

## 7. Risks

Check that overrides cannot downgrade urgent tickets. Test R21-b for a near match.
