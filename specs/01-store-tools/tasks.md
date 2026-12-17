# Tasks: Store tools and privacy

- Plan: [Feature 1 test and implementation plan](plan.md)

Work in order. Each task takes at most 30 minutes. Record test outcomes in [WORKFLOW.md](../../WORKFLOW.md) and commit each verified task. Keep implementation on hold until the test tasks are complete.

- [x] 1 (R1–R6, 25 min) Write the ten lookup, privacy and search tests in `tests/test_store.py`. Run `uv run pytest tests/test_store.py` and record the expected missing behavior.
- [x] 2 (R7–R14, 30 min) Add the twelve refund tests in `tests/test_store.py`. Verify the 24 category cases, cutoff dates, amount, duplicates and numbering are represented. Run the tests and record expected failures.
- [x] 3 (R15–R18, 25 min) Add five ticket and history tests in `tests/test_store.py`. Run `uv run pytest` and confirm all 27 planned tests are present. Distinguish missing implementation from fixture or syntax errors.
- [x] 4 (R5, 15 min) Implement `mask_pii` in `copilot/safety.py`. Verify both R5 tests, including preservation of prices and order IDs.
- [x] 5 (R1, R18, 20 min) Implement ID normalization and store initialization in `copilot/store.py`. Verify R1 tests and empty histories on two new stores.
- [x] 6 (R2–R4, 25 min) Implement order lookup in `copilot/store.py`. Verify fields, totals and the two distinct masks using QB-1001 and QB-1018.
- [x] 7 (R6, 15 min) Implement product search in `copilot/store.py`. Verify both R6 tests and rerun R1–R6.
- [x] 8 (R7–R12, 30 min) Implement refund eligibility and line amounts in `copilot/store.py`. Verify R7–R11 including the day-seven amount and zero amounts on refusal.
- [x] 9 (R12–R14, 25 min) Add duplicate checks, issuance and refund history in `copilot/store.py`. Run R7–R14 together and confirm refusals never advance numbering.
- [x] 10 (R15–R18, 25 min) Implement ticket validation, creation and ticket history in `copilot/store.py`. Verify R15–R18 and run the complete store suite.
- [x] 11 (R1–R18, 15 min) Independently compare the assignment Part 7 examples with actual results. Record discrepancies and resolve them before final checks.
- [x] Last (R1–R18, 10 min) Run `uv run pytest` and `git diff --check`. Confirm all criteria pass, data is unchanged and no secrets or logs are staged. Mark the spec Done and record the evidence separately from PR and merge status.
