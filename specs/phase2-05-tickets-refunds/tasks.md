# Feature 5 verification checklist

Stage A passed locally. Independent review and contract-dependent work remain open.

## After planning approval

- [x] Scope approved. All commits withheld by owner instruction.
- [x] R15-R18 Validation, masking, numbering and isolated histories.
- [x] SQLite Initialization, reopening, separate files and restart in a new process.
- [x] SQLite Invalid file and forced post-insert failure, rollback and safe errors.
- [x] R7-R14 Existing eligibility matrix, revalidation, exact amount, refusal and numbering.
- [x] R13 One successful refund across simultaneous attempts and no repeat after restart.
- [x] G8/G10 Existing approval, rejection and invalid refund regression tests.
- [x] G9 Rejected calls and limits across resumes.
- [x] Stage A offline regression suite passed 226 tests including five new tests.

## Outside Stage A
- [ ] G4 Verify three blocked messages create one masked high-priority flag ticket and further strikes do not duplicate it.
- [ ] K7 Test a scripted search miss offers a ticket without guessing an answer. Verify a hit retains its source and cannot authorize payment.

## After the corresponding contract is available

- [ ] T3/T11 Test every permitted and forbidden transition, restart visibility and staff command output against the official matrix.
- [ ] T4/T6 Test help miss, explicit human request and escalation cases with scripted triage. Check reason and priority against the official mapping.
- [ ] T7 Test repeat and distinct issues, different customers and requests after closure against the official definition of an open issue.
- [ ] T8/G17 Cover below, at and above the documented boundary, including staff escalation above it. Assert exact outcomes only after approval rules are resolved.
- [ ] Run `uv run --locked pytest tests` offline including Phase 1, Feature 4 and new tests. Verify no secrets, SQLite files or logs enter Git.
- [ ] Record independent review and remaining acceptance gaps.
