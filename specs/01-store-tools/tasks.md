# Tasks: Store tools and privacy

- Plan: [Feature 1 implementation and test plan](plan.md)
- Scope: [Revision 2 of the specification](spec.md). The earlier checklist covered 27 criteria. These tasks track the 35-criterion revision.

Work in order, one task at a time. Each dependency is the preceding task ID. Routine recovery commits are authorized. Independent sign-off remains with the student. Update this checklist and record results in `WORKFLOW.md` for each task. File lists below identify the work beyond that routine tracking.

For T02 to T08, run `uv run pytest tests/test_store.py -v` after each group. Record passes for existing behavior and expected failures for demonstrated gaps. An import or environment failure does not prove missing behavior. Commit tests before changing application code. For T10 to T15, run the mapped tests and the store suite after each task. Change only the listed module when a test demonstrates a gap. If the behavior already passes, record verification without rewriting it.

### Review and tests

- [ ] **T01** (15 min) Review the baseline and document set.
  - Rules and criteria: R1 to R18, all 35 IDs in plan Section 6.
  - Files: `specs/01-store-tools/spec.md`, `plan.md`, `tasks.md` in this folder.
  - Depends on: Student confirmation of revision 2 and the intended feature branch.
  - Done When: The spec status matches the confirmed review, all 35 mappings are accounted for and the reviewed documents are committed before feature code.

- [x] **T02** (20 min) Review lookup and display assertions.
  - Rules: R1, R2, R3, R4. Criteria: R1-a, R1-b, R2-a, R2-b, R3-a, R4-a.
  - Files: `tests/test_store.py`.
  - Depends on: T01.
  - Done When: All accepted and malformed IDs, missing records, exact order and item fields, totals, display phone and complete masked note are asserted.

- [x] **T03** (15 min) Extend masking examples.
  - Rules: R5. Criteria: R5-a, R5-b, R5-c.
  - Files: `tests/test_store.py`.
  - Depends on: T02.
  - Done When: R5-c preserves ordinary text exactly and R5-a and R5-b cover all four labels and separator variants.

- [x] **T04** (15 min) Extend catalogue search examples.
  - Rules: R6. Criteria: R6-a, R6-b, R6-c.
  - Files: `tests/test_store.py`.
  - Depends on: T03.
  - Done When: R6-c covers partial SKUs and out-of-stock tomatoes alongside the five-result cap, empty query and exact product fields.

- [x] **T05** (25 min) Extend eligibility and matrix checks.
  - Rules: R7, R8, R9, R10. Criteria: R7-a, R7-b, R8-a, R9-a, R10-a.
  - Files: `tests/test_store.py`.
  - Depends on: T04.
  - Done When: All four undelivered statuses, absent and mixed-case SKUs, reason variants and all 24 matrix results include amount and refusal assertions.

- [x] **T06** (20 min) Add missing date boundaries and verify amounts.
  - Rules: R11, R12. Criteria: R11-a, R11-b, R11-c, R11-d, R11-e, R11-f, R12-a.
  - Files: `tests/test_store.py`.
  - Depends on: T05.
  - Done When: Days 0, 1, 2, 6, 7 and 8 are covered. F-102 returns Rs 520 on check and issuance without delivery.

- [x] **T07** (25 min) Exercise revalidation and duplicate refusals.
  - Rules: R13, R14. Criteria: R13-a, R14-a, R14-b, R14-c.
  - Files: `tests/test_store.py`.
  - Depends on: T06.
  - Done When: Tests compare histories after duplicate, late, absent SKU, unknown reason and incompatible category attempts. Subsequent approvals retain sequential IDs.

- [x] **T08** (30 min) Complete ticket and history coverage.
  - Rules: R15, R16, R17, R18. Criteria: R15-a, R15-b, R16-a, R17-a, R17-b, R18-a, R18-b.
  - Files: `tests/test_store.py`.
  - Depends on: T07.
  - Done When: Tests cover lengths 0, 1, 200 and 201 before masking, optional and unknown orders, 24 valid pairs, invalid choices, refusal between successes, exact history records and two independent stores.

- [x] **T09** (15 min) Review and commit the test changes before application work.
  - Rules and criteria: R1 to R18, all 35 IDs listed in T02 to T08.
  - Files: `tests/test_store.py` and `WORKFLOW.md`.
  - Depends on: T08.
  - Done When: All 35 mapped tests collect, pass or fail for documented behavioral reasons, and the reviewed tests are committed separately from application changes. Any environment blocker keeps this task open.

### Verify and correct only demonstrated gaps

- [x] **T10** (15 min) Verify free-text masking.
  - Rules: R5. Criteria: R5-a, R5-b, R5-c.
  - Files: `copilot/safety.py`.
  - Depends on: T09.
  - Done When: All four labels replace only matched text and the ordinary-text example remains identical.

- [x] **T11** (25 min) Verify initialization, normalization and order display.
  - Rules: R1, R2, R3, R4. Criteria: R1-a, R1-b, R2-a, R2-b, R3-a, R4-a.
  - Files: `copilot/store.py`.
  - Depends on: T10.
  - Done When: Lookup returns the exact fields, two correct line totals and distinct phone and note masks. Unknown orders yield no record.

- [x] **T12** (15 min) Verify catalogue filtering.
  - Rules: R6. Criteria: R6-a, R6-b, R6-c.
  - Files: `copilot/store.py`.
  - Depends on: T11.
  - Done When: Both partial searches, stock flags, empty results and the five-match ceiling pass.

- [x] **T13** (25 min) Verify deterministic eligibility and line amounts.
  - Rules: R7, R8, R9, R10, R11, R12. Criteria: R7-a, R7-b, R8-a, R9-a, R10-a, R11-a, R11-b, R11-c, R11-d, R11-e, R11-f, R12-a.
  - Files: `copilot/store.py`.
  - Depends on: T12.
  - Done When: All status, item, reason, matrix and date checks pass without history changes. Verify the R12-a check amount here and repeat issuance in T14.

- [x] **T14** (25 min) Verify issuance and refund records.
  - Rules: R12, R13, R14. Criteria: R12-a, R13-a, R14-a, R14-b, R14-c.
  - Files: `copilot/store.py`.
  - Depends on: T13.
  - Done When: Rechecking the same line prevents duplicates. Refusals preserve histories and identifiers. Approved amounts equal the order line totals.

- [x] **T15** (30 min) Verify tickets and instance isolation.
  - Rules: R15, R16, R17, R18. Criteria: R15-a, R15-b, R16-a, R17-a, R17-b, R18-a, R18-b.
  - Files: `copilot/store.py`.
  - Depends on: T14.
  - Done When: Validation precedes mutation. All ticket boundaries, sequential identifiers, exact history fields and independent stores pass.

- [ ] **T16** (25 min) Complete the Feature 1 review.
  - Rules and criteria: R1 to R18, all 35 IDs listed in T02 to T08.
  - Files: `WORKFLOW.md`, `specs/01-store-tools/tasks.md` and `specs/01-store-tools/spec.md` for status only.
  - Depends on: T15.
  - Done When: All 35 mapped tests and `uv run pytest` pass, `git diff --check` passes, the supplied data is unchanged and the student confirms the manual checks for masked lookup, duplicate refusal and ticket numbering. Record evidence before marking the spec Done. Track PR and merge separately.

Recovery evidence on 18 December 2026. Commit 12f408c preserves the separate test revision. All 35 mapped functions ran across 80 passing cases. T01 and T16 remain open for student review and manual confirmation.
