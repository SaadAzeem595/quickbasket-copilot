# Feature 5 implementation plan

## Stage A outcome and prioritized issues

Stage A passed locally with 226 tests. The private Store._open_sqlite helper
opens an explicit file with short-lived connections. The temporary layout
mirrors append-only Phase 1 histories. No production path or migration is set.
The owner authorized implementation while withholding commit approval.

1. P0 blocked — Obtain the Phase 2 assignment, technical and client contracts.
   Confirm ownership, storage, interfaces, T5, T9, T10 and X3.
2. P0 blocked — Resolve T8/G17 against G8 before changing refund authorization.
3. P1 blocked — Define T3, T4, T6 and T7 before lifecycle or handover integration.
4. P1 blocked — Confirm T11 staff commands and outputs before CLI work.
5. Independent verification pending — Feature 4 official corpus, E1/E2 and
   student review remain separate from this storage checkpoint.

## Implementation sequence

1. Start with failing tests in `tests/test_store.py` for existing behavior and
   `tests/test_persistence.py` for reopening a temporary SQLite file. Preserve
   Phase 1 construction and return shapes in TECH-REQUIREMENTS.md section 4.
2. Keep `copilot/store.py` responsible for validation and refund calculations.
   Use Python's sqlite3 with an explicitly selected persistent database for the
   new workflow. Keep the Phase 1 default isolated. Decide the exact database
   path and public entry point from the Phase 2 contract. No ORM or global connection.
3. Persist validated tickets and refunds. Recheck and write a refund atomically.
   Enforce uniqueness at the database boundary using the existing normalized
   order and SKU identity, subject to the official item-line contract. Roll back
   failed writes. Only define open-ticket uniqueness after T7 is supplied.
4. Reuse `copilot/triage.py` for structured classification, `copilot/safety.py`
   for masking and `copilot/logs.py` for audit events. Keep the approval interrupt
   in `copilot/agent.py`. Use fake search hits and misses shaped like
   `copilot/rag.py::search_help` in handover tests. No RAG changes.
5. Add only confirmed staff subcommands in `copilot/cli.py` with output tests
   in `tests/test_staff.py`. Keep ticket validation in the store. Reuse
   `tests/fakes.py` and extend existing triage and guardrail tests as needed.

## Decision gates

- Independent under explicit Stage A approval without a commit: characterize
  Phase 1 contracts, test persistence round trips and duplicate refund attempts
  in temporary databases. Keep draft fixtures separate from official schemas.
- Before finalizing storage or handover: obtain Phase 2 assignment, technical
  requirements and client rules for record fields, customer ownership, database
  location, T3 transitions, T4 triggers, T6 priorities, T7 identity and T11 CLI.
- Before customer refund routing: resolve T8/G17 against Phase 1 G8 and AGENTS.md.
  Do not bypass staff approval. No funds or live customer data in tests.
- Official retrieval-dependent checks still require the Feature 4 corpus and
  E1/E2 calibration. No production cutoff is selected here.

Use one failing test per criterion, implement only the behavior it demonstrates,
then rerun focused tests and the complete offline suite. Record evidence in
WORKFLOW.md. File names for new modules and tests are proposals pending the contract.
