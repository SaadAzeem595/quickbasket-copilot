# Tasks: Support chat and masked logs

- Plan: [Implementation plan](plan.md)

- [x] 1. Script R24–R29 and L1–L8 in tests/test_agent.py and tests/test_logs.py. Confirm missing behavior (up to 30 minutes)
- [x] 2. Implement recursive logging and counts. Verify L1, L4 and L7 (up to 30 minutes)
- [x] 3. Build agent, tools, memory and error middleware. Verify R24–R26, R28, L2, L3 and L5 (up to 30 minutes)
- [x] 4. Implement terminal chat, staff review and logs. Verify R27, R29, L6 and L8 and run the full suite (up to 30 minutes)

- [x] Integrate expanded agent and log tests in 39fe4da. The full offline suite passed after guardrail fixes.
- [ ] Independently check memory, new chat, ticket creation, log summary, last 20 events and masked phone search.
