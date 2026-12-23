# Feature 5 verification checklist

Stage A passed locally. Independent review and contract-dependent work remain open.

## After planning approval

- [x] Stage A approved and later checkpointed at f764421. See workflow for commit sequencing.
- [x] R15-R18 Validation, masking, numbering and isolated histories.
- [x] SQLite Initialization, reopening, separate files and restart in a new process.
- [x] SQLite Invalid file and forced post-insert failure, rollback and safe errors.
- [x] R7-R14 Existing eligibility matrix, revalidation, exact amount, refusal and numbering.
- [x] R13 One successful refund across simultaneous attempts and no repeat after restart.
- [x] G8/G10 Existing approval, rejection and invalid refund regression tests.
- [x] G9 Rejected calls and limits across resumes.
- [x] Stage A offline regression suite passed 226 tests including five new tests.

## Remaining work by [plan task](plan.md)

- [x] X3 Guide §16 isolated SQLite unit cases in memory, including rollback. Seven persistence tests and 228 total passed. File-backed restart retained.

The following tasks await approval and the respective contract gates.

- [ ] B1 X3/R15–18 confirm persistent application entry and ownership.
- [ ] B2 T3 verify initial state and retrieval contract.
- [ ] B3 T3 test valid and invalid transitions and rollback.
- [ ] B4 T7 verify one open issue across connections, separate from G4.
- [ ] B5 T6/T4 verify structured output and official priority mapping.
- [ ] B6 K7/T4/A5 verify citation, offer and creation behavior with fakes.
- [ ] B7 T8/G17/G8–10 verify explicit routing, approval and rejection rules.
- [ ] B8 T11 test documented commands with persisted records.
- [ ] B9 A7/X3/E2 complete customer integration and separate live evaluation.
- [ ] Map T5/T9/T10 only after receiving definitions.
- [ ] Record independent review, complete offline results and PR evidence.

## 5B

- [x] Capture failing ownership, tool and chat tests.
- [x] Verify trusted associations, denials, field filtering and isolation.
- [x] Run full regression and assess synthetic Gemini access.
- [ ] Obtain authoritative production associations and field contract.

## 5C

- [x] Record failing lifecycle, ownership and duplicate tests.
- [x] Verify transitions, priority, history, concurrency and rollback.
- [x] Verify scoped creation, retrieval, ordering and legacy compatibility.
- [ ] Obtain authoritative T3, T4, T6 and T7 contracts.

## 5D

- [x] Record RED for scoped refund tools and trusted approval.
- [x] Verify lifecycle, confirmation, isolation, local execution and regressions.
- [ ] Obtain official automatic limits and production staff authorization.
