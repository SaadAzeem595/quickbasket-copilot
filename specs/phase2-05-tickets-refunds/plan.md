# Feature 5 implementation plan

## Baseline and decision gates

Stage A passed locally at f764421. Preserve the private SQLite helper, existing
Phase 1 signatures and staff approval. [Spec](spec.md) records the current
fields. [Matrix](../phase2.md) gives page references and delivery dependencies.

P0 missing inputs are the customer change list, ownership and storage contract,
T3 transitions, T4 triggers, T6 fields, T7 issue key and the T8/G17 exception
to G8. T5, T9 and T10 cannot be planned without definitions. P1 obtain T11
syntax, arguments, output and error handling. No new interfaces approved.

## Smallest test-first sequence

**Independent X3 test support, before B1.** In tests/test_persistence.py
exercise separate SQLite :memory: connections and a forced failed write.
Verify real table rows, isolation, duplicate refusal, rollback and ID reuse
after failure. Reuse Store._open_sqlite in copilot/store.py with a test-owned
connection for the duration of each case. Reuse initialization and transaction
code. Keep short-lived connections for paths. No public interface change.
Run focused persistence tests then all offline tests.

All paths below are relative to copilot/ for code and tests/ for tests.
These are task labels, not new assignment IDs. Confirm each missing input
before its test. First commit reviewed planning separately when authorized.
Use one failing criterion at a time, verify focused and full offline suites,
then record evidence in WORKFLOW.md. No live model or customer data.

| Task and rules | Dependency | Test first and acceptance | Minimal files and reuse |
|---|---|---|---|
| B1 X3, R15–18, A3 | Supplied fields, path and owner binding | test_persistence.py create and reopen, compare exact record and sequence, reject invalid order without write | store.py reuse create_ticket validation, mask_pii, explicit file and transaction. Change only required fields |
| B2 T3, X3 | B1, initial status and lookup contract | test_store.py and test_persistence.py read exact initial state and specified missing-ticket result, preserve staff history keys | store.py reuse list_tickets and parameterized reads |
| B3 T3, X3 | B2, full transition matrix | test_persistence.py parameterize every allowed and forbidden pair. Reopen after each, compare persisted result, force failure and verify no partial update | store.py validate and write in existing transaction |
| B4 T7 | B3, definition of issue, owner and open states | test_persistence.py repeat same issue concurrently and across restart, contrast distinct and closed issues using supplied expectations | store.py reuse serialized writes. Keep G4 chat flags separate |
| B5 T6, T4 | Supplied fields and priority mapping | test_triage.py script each trigger and compare reason, priority and structured result | triage.py reuse structured output and fakes.py, preserve R19–23 as staff behavior |
| B6 T4, K7, A5 | B4–5, offer vs creation contract, customer tool boundary | test_agent.py script search hit, miss and documented handovers. Cite supported facts, offer on miss, create exactly as instructed | agent.py reuse rag.search_help results, store.py and logs.py. Defer customer binding to backend |
| B7 T8, G17, G8–10 | Written approval exception, limits, ticket routing and resolution contract | test_guardrails.py and test_persistence.py check below/at/above Rs 1,000, rejects, repeats, limits and approval cannot override eligibility. Above routes to staff | store.py reuse R7–14 recheck and uniqueness, agent.py approval, logs.py decision events. Never infer permission from log format |
| B8 T11 | B2–3 and technical §3, B7 for any refund actions | test_staff.py check staff tickets after restart, then exact outputs and failures for each documented command | cli.py reuse parser and Store methods, no direct SQL |
| B9 X3, A7, E2 | B1–8, authenticated customer flow and cases | test_agent.py and test_persistence.py check scoped history, isolated customers and restart. Separately count actual handovers on ten official cases | Reuse store.py, triage.py and agent.py. Integration and live scoring depend on later work |

No ORM, new service or RAG change. Existing verified X3 tests stand independently.
No confirmed missing DDL constraint warrants a schema rewrite. Only add the
approved database path and its sidecars to .gitignore if outside ignored paths.

## 5B - Verified identity at order lookup

Use temporary JSON inputs, synthetic accounts and fake model calls for RED.
Keep only canonical ID pairs in memory. Current SQLite stores tickets and
refunds, with no account or order tables for foreign keys. Reuse Store for
order reads and the existing session resolver at tool execution. Test the
same chat entry with two logins. Run focused and complete offline tests
before optional synthetic Gemini checks. Production requires trusted links.

## 5C plan

Test isolated memory databases, file restart and concurrent writers first.
Reuse Store validation, masking, ID allocation and BEGIN IMMEDIATE. Add current
state with a unique active owner/issue index and append-only event history.
Require expected revision on trusted staff edits. Exercise forced rollback,
cross-owner reads and reopening collisions. Defer refund approval to 5D and
customer HTTP ticket endpoints to 6H.

## 5D plan

Test first with isolated SQLite and controlled UTC time. Share Store issuance
inside a transaction. Enforce immutable details and unique item reservations
in SQLite. Use injected staff capabilities only in trusted application code.
Commit execution reservation before local issuance. Reconcile stranded work
manually. Test rollback and races across connections.
