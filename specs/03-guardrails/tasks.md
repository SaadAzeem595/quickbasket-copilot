# Tasks: Guardrails and evaluations

- Plan: [Feature 3 plan](plan.md)

This revision covers existing code and the expanded criteria. Work in order. T01–T06 form the requested RED test-writing stage. Keep existing assertions, use independent fake fixtures and record actual outcomes. Run uv run pytest tests/test_guardrails.py and uv run pytest before the RED commit. An assertion failure can establish a gap. Collection failures cannot.

- [ ] T01 (25 min, G1–G3) Test boundaries, phrase matching and blocked history. | Files: tests/test_guardrails.py | Done when: The corresponding plan rows collect and have recorded offline outcomes.
- [ ] T02 (25 min, G4–G6) Test thread strikes, hardened instructions and unsafe batches. | Files: tests/test_guardrails.py | Done when: The corresponding plan rows collect and have recorded offline outcomes.
- [ ] T03 (25 min, G7, L3-c, L4-c) Test privacy, metadata and audit limits. | Files: tests/test_guardrails.py | Done when: The corresponding plan rows collect and have recorded offline outcomes.
- [ ] T04 (25 min, G8, L6-a) Test ordered approval, CLI and decision logging. | Files: tests/test_guardrails.py | Done when: The corresponding plan rows collect and have recorded offline outcomes.
- [ ] T05 (25 min, G9–G10) Test run and thread budgets and Store revalidation. | Files: tests/test_guardrails.py | Done when: The corresponding plan rows collect and have recorded offline outcomes.
- [ ] T06 (25 min, G11–G12) Test offline scoring, rejection and report generation. | Files: tests/test_guardrails.py | Done when: The corresponding plan rows collect and have recorded offline outcomes.

Verify each GREEN task separately with its mapped tests and the regression suite. Correct only demonstrated gaps, record evidence in WORKFLOW.md and commit verified work. Keep unrelated failures visible.

- [ ] T07 (25 min, G1–G3) Verify and correct the mapped behavior. | Files: copilot/safety.py | Done when: All boundary cases and 21 phrases return the specified first result.
- [ ] T08 (25 min, G3–G4) Verify and correct the mapped behavior. | Files: copilot/agent.py | Done when: Blocks cost zero calls and mixed strikes produce one ticket per thread.
- [ ] T09 (25 min, G5–G6) Verify and correct the mapped behavior. | Files: copilot/agent.py | Done when: Prompt is complete and a leaking batch produces no dispatch or replay.
- [x] T10 (25 min, G7) Verify and correct the mapped behavior. | Files: copilot/agent.py | Done when: Exact R5 masks reach both boundaries with Gemini metadata intact.
- [ ] T11 (25 min, L3-c, L4-c) Verify and correct the mapped behavior. | Files: copilot/agent.py, copilot/logs.py | Done when: Warnings, lengths, safe output and summary counts match the audit table.
- [ ] T12 (25 min, G8, L6-a) Verify and correct the mapped behavior. | Files: copilot/cli.py | Done when: Staff see amount and details, give reasons and resume once on the same thread.
- [ ] T13 (25 min, G8, G10) Verify and correct the mapped behavior. | Files: copilot/agent.py | Done when: Only approved actions execute and late or duplicate refunds preserve history.
- [ ] T14 (25 min, G9) Verify and correct the mapped behavior. | Files: copilot/agent.py | Done when: Eight-call run budgets reset on resume and a third issuance never executes.
- [ ] T15 (25 min, G11–G12) Verify and correct the mapped behavior. | Files: evals/run_evals.py | Done when: Offline fixtures show correct first-tool and safety scores, rejection and safe reports.
- [ ] T16 (25 min, G1–G12) Verify and correct the mapped behavior. | Files: WORKFLOW.md | Done when: Full offline suite and diff checks pass, with independent and live checks recorded separately.
- [ ] T17 (25 min, G11–G12) Evaluate live cases. | Files: evals/results.md | Done when: A separately authorized live run records measured support and attack scores against 9/12 and 10/10, with no payments.
