# Tasks: Support chat and logs

- Plan: [Feature 2 plan](plan.md)
- Scope: [Checked criteria](spec.md#4-acceptance-criteria)

This checklist tracks the revised specification. Work in order, one task at a time. Each task depends on the preceding ID, starting from the committed plan. Use the criterion rows in plan Section 6 for exact test names and assertions. Retain existing coverage, including the staff rejection regression.

For each test task, review existing assertions first and add missing cases before application edits. Run `uv run pytest` with the listed test files and record the named outcomes in `WORKFLOW.md`. A demonstrated behavioral failure is valid test-first evidence. Resolve collection or environment errors separately. Commit reviewed tests before the paired implementation task.

For each verification task, run the paired tests first. Change only the listed module for demonstrated gaps. If already green, record verification without rewriting. Run `uv run pytest tests/test_agent.py tests/test_logs.py` and `uv run pytest` before closing each pair. Record results, tick only verified work and commit each reviewed task. Use offline fakes and temporary logs throughout.

- [ ] T01 (20 min, L1-a L4-a L4-b) Test JSONL and privacy. | Files: `tests/test_logs.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T02 (25 min, L1-a L4-a L4-b) Verify and correct JSONL and privacy. | Files: `copilot/logs.py` | Done when: Two records round-trip, nested secrets and private values disappear, and both cutoff cases preserve original lengths.

- [ ] T03 (20 min, L7-a L7-b) Test summary counts. | Files: `tests/test_logs.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T04 (25 min, L7-a L7-b) Verify and correct summary counts. | Files: `copilot/logs.py` | Done when: Missing and mixed files yield exactly the specified eight counters.

- [ ] T05 (20 min, R24-a R24-b R24-c) Test tool contracts and staff interrupt, including metadata and call IDs across a multi-tool turn. | Files: `tests/test_agent.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T06 (25 min, R24-a R24-b R24-c) Verify and correct tool contracts and staff interrupt. | Files: `copilot/agent.py` | Done when: All five bindings match, permitted calls delegate once and unapproved calls leave refund history empty. Gemini metadata and call IDs survive unchanged.

- [ ] T07 (20 min, R25-a R25-b R25-c) Test policies and grounding. | Files: `tests/test_agent.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T08 (25 min, R25-a R25-b R25-c) Verify and correct policies and grounding. | Files: `copilot/agent.py` | Done when: The actual prompt and order and eligibility traces match the mapped examples.

- [ ] T09 (20 min, R25-d R25-e) Test language and escalation. | Files: `tests/test_agent.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T10 (25 min, R25-d R25-e) Verify and correct language and escalation. | Files: `copilot/agent.py` | Done when: All three scripts, scope redirection and the returned cancellation ticket are verified.

- [ ] T11 (20 min, R26-a R26-b) Test checkpoint isolation. | Files: `tests/test_agent.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T12 (25 min, R26-a R26-b) Verify and correct checkpoint isolation. | Files: `copilot/agent.py` | Done when: A retains its order across B and both saver modes work independently.

- [ ] T13 (20 min, L2-a L3-a L5-a) Test audit order and timing. | Files: `tests/test_logs.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T14 (25 min, L2-a L3-a L5-a) Verify and correct audit order and timing. | Files: `copilot/agent.py` | Done when: Successful calls log the correct thread, sequence, inputs and timing. A raising call records one failed attempt.

- [ ] T15 (20 min, R28-a L3-b) Test tool exception recovery. | Files: `tests/test_agent.py`, `tests/test_logs.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T16 (25 min, R28-a L3-b) Verify and correct tool exception recovery. | Files: `copilot/agent.py` | Done when: The failed call ID matches, safe error events appear once and the next turn succeeds.

- [ ] T17 (20 min, R29-a R27-b) Test settings and terminal commands. | Files: `tests/test_agent.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T18 (25 min, R29-a R27-b) Verify and correct settings and terminal commands. | Files: `copilot/cli.py` | Done when: The factory supplies the model once, new changes threads and exit stops locally.

- [ ] T19 (20 min, R27-a) Test progress and checked output. | Files: `tests/test_agent.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T20 (25 min, R27-a) Verify and correct progress and checked output. | Files: `copilot/cli.py` | Done when: Two tool names precede one final reply with no raw tokens. Inspect preserved metadata and call IDs in the agent trace.

- [ ] T21 (20 min, L8-a) Test terminal log reporting. | Files: `tests/test_logs.py` | Done when: All mapped cases collect and their baseline outcomes are recorded.
- [ ] T22 (25 min, L8-a) Verify and correct terminal log reporting. | Files: `copilot/cli.py` | Done when: Summary and tail commands work offline for short and long files without model setup.

- [ ] T23 (20 min, R24–R29 and L1–L8) Review coverage and middleware order. | Files: `plan.md`, `WORKFLOW.md` | Done when: All 24 current criteria have passing evidence, approval precedes execution, and the three Feature 3 integrations are listed separately.
- [ ] T24 (20 min, final review) Run `uv run pytest` and `git diff --check`. | Files: `WORKFLOW.md`, `specs/02-agent-logs/spec.md`, `specs/02-agent-logs/tasks.md` | Done when: All tests pass, independent checks are confirmed by the student and the Feature 2 spec is marked Done. Track PR and merge separately.

### Feature 3 handoff

L3-c, L4-c and L6-a have named tests in the plan. Complete their guardrail integration in Feature 3. Keep the existing refund interrupt and rejection test active throughout Feature 2. Never substitute automatic execution for staff approval.
