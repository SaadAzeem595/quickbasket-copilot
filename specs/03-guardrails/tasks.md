# Tasks: Guardrails and evaluations

- Plan: [Implementation plan](plan.md)

- [x] 1. Write fake-model and scoring tests for G1–G12. Confirm failures (up to 30 minutes)
- [x] 2. Implement check_input and check the complete phrase list (up to 30 minutes)
- [x] 3. Integrate guardrails and exercise isolated chat histories, approval and limit boundaries (up to 30 minutes)
- [x] 4. Implement the evaluation runner with automatic rejection, separate logs and report checks (up to 30 minutes)
- [x] 5. Run the complete offline suite and verify no real credentials are used (up to 30 minutes)
- [ ] 6. Run live evaluations once credentials are configured and record measured scores (up to 30 minutes)

## Recovery checks

- [x] G7. Normalize LangChain redaction labels in the existing middleware. All 21 selected privacy, leak, history and metadata tests passed.

- [x] G8. Preview eligibility from the same store before the decision. All 36 selected approval, limit, money, CLI and logging cases passed, including Rs 520 and Rs 6500.

- [x] G12. Script structured triage alongside support replies in the temporary report fixture. All 13 selected evaluation and triage checks passed. Synthetic results are only test assertions.

- [x] G5 and G8 regression. An incomplete order caused a preview error. The approval pause now survives, staff see an unavailable amount and only the exception class is logged. All 186 offline cases passed.
