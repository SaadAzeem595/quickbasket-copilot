# Plan: Support chat and masked logs

- Spec: [Feature scope](spec.md)

## 1. Approach

Wrap tool calls with timing and error handling. Read thread_id from the active graph configuration. Use a memory saver and human approval from the first version. Place logging outside the guardrails so final replies are checked before logging.

## 2. Files

copilot/agent.py binds store tools. copilot/logs.py writes log_event and reads summarize_logs. copilot/cli.py dispatches chat and logs. Tests use tests/fakes.py.

## 3. Data

Use a fresh store and checkpointer per isolated test. A conversation configuration carries {"configurable":{"thread_id":"A"}}. Write masked JSON Lines to tmp_path in tests.

## 4. Functions

Use build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl") and the exact interfaces in [technical requirements](../../TECH-REQUIREMENTS.md) sections 4–7.

## 5. Screens

Show tool names during work and only the checked reply at the end. The approval description uses Store.check_refund on the active store. Staff see the amount or a warning before deciding. Only an approved issue_refund can change refund history.

## 6. Test plan

| Test name | Checks criterion | Test file |
|---|---|---|
| test_R24a_tools | R24-a | tests/test_agent.py |
| test_R25a_prompt | R25-a | tests/test_agent.py |
| test_R26a_memory | R26-a | tests/test_agent.py |
| test_R27a_cli | R27-a | tests/test_agent.py |
| test_R28a_failure | R28-a | tests/test_agent.py |
| test_R29a_settings | R29-a | tests/test_agent.py |
| test_L1a_jsonl | L1-a | tests/test_logs.py |
| test_L2a_thread | L2-a | tests/test_logs.py |
| test_L3a_events | L3-a | tests/test_logs.py |
| test_L4a_privacy | L4-a | tests/test_logs.py |
| test_L5a_details | L5-a | tests/test_logs.py |
| test_L6a_decision | L6-a | tests/test_logs.py |
| test_L7a_summary | L7-a | tests/test_logs.py |
| test_L8a_tail | L8-a | tests/test_logs.py |
| test_L3b_failure_events | L3-b | tests/test_logs.py |
| test_L4b_truncation | L4-b | tests/test_logs.py |

## 7. Risks

Test interrupted turns with the same thread ID. Confirm that tool failures and blocked messages never expose raw exceptions, secrets or personal data.
