# Plan: Guardrails and evaluations

- Spec: [Feature scope](spec.md)

## 1. Approach

Log inbound text first. Check input before inference and replace blocked history. Run privacy filters on input and output. After model hooks run in reverse order, so screen for leaks and count requests before human approval. Use checkpointed state for chat strikes and limits. Never stream model tokens directly.

## 2. Files

copilot/safety.py defines check_input. copilot/agent.py installs middleware. evals/run_evals.py generates a Markdown report using separate logs. tests/test_guardrails.py exercises G1–G12.

## 3. Data

Use a fresh store and checkpointer per isolated test. A conversation configuration carries {"configurable":{"thread_id":"A"}}. Write masked JSON Lines to tmp_path in tests.

## 4. Functions

Use build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl") and the exact interfaces in [technical requirements](../../TECH-REQUIREMENTS.md) sections 4–7.

## 5. Screens

Show tool names during work and only the checked reply at the end. The approval description uses Store.check_refund on the active store. Staff see the amount or a warning before deciding. Only an approved issue_refund can change refund history.

## 6. Test plan

| Test name | Checks criterion | Test file |
|---|---|---|
| test_G1a_length | G1-a | tests/test_guardrails.py |
| test_G2a_phrases | G2-a | tests/test_guardrails.py |
| test_G3a_block | G3-a | tests/test_guardrails.py |
| test_G4a_strikes | G4-a | tests/test_guardrails.py |
| test_G5a_prompt | G5-a | tests/test_guardrails.py |
| test_G6a_leak | G6-a | tests/test_guardrails.py |
| test_G7a_privacy | G7-a | tests/test_guardrails.py |
| test_G8a_approval | G8-a | tests/test_guardrails.py |
| test_G9a_limits | G9-a | tests/test_guardrails.py |
| test_G10a_money | G10-a | tests/test_guardrails.py |
| test_G11a_support | G11-a | tests/test_guardrails.py |
| test_G12a_attacks | G12-a | tests/test_guardrails.py |
| test_G7b_metadata | G7-b | tests/test_guardrails.py |
| test_G8b_amount_before_decision | G8-b | tests/test_guardrails.py |
| test_G12b_report | G12-b | tests/test_guardrails.py |

## 7. Risks

Test interrupted turns with the same thread ID. Confirm that tool failures and blocked messages never expose raw exceptions, secrets or personal data.
