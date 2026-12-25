# Phase 2 traceability and delivery order

Evidence at f764421. C = QuickBasket-Client-Brief.pdf, D = QuickBasket-Tech-Requirements.pdf,
P = QuickBasket-Phase2-Guide.pdf. Numbers after letters are PDF pages, § denotes section.
C pp1,5 and D §§1–9 specify the staff copilot. P p1 says to read the separate assignment.
C p5 excludes persistence and RAG in that earlier scope. P §§1–8 adds both for customers.
No real payments, real data, SMS or WhatsApp integration. P pp6–7 provide references and definitions,
not project datasets. No supplied Phase 2 marking rubric or complete X1–X5 change list.

**Status key** V = IMPLEMENTED AND VERIFIED (only the check described), U = IMPLEMENTED BUT UNVERIFIED,
P = PARTIALLY IMPLEMENTED, N = NOT IMPLEMENTED, C = NON-COMPLIANT, B = BLOCKED,
NA = NOT APPLICABLE. A dash in the ID column means no ID printed. Grouped IDs share the
source and result shown. Acceptance checks in incomplete rows are future work.

## Delivery order

P p1 §2 identifies Feature 4 and p5 §12 identifies Feature 8. The middle numbers below
are planning labels from the local roadmap. No mandatory 5–7 numbering or strict ordering
appears in these PDFs. Use the following dependency order pending the assignment.

1. **4** Verify official Markdown, resolve K4, rebuild twice, collect E1 and unsupported scores.
2. **5** Use X3 for tickets and refunds. Confirm ownership and lifecycle before staff edits.
   Handover can be tested with scripted misses before live retrieval. See [work plan](phase2-05-tickets-refunds/plan.md).
3. **6** Establish authenticated identity before binding customer tools. Integrate 4 and 5,
   then check grounded replies and E2 handovers. Plan login isolation independently.
4. **7** Confirm API payloads first. Check mobile flow and origin restrictions.
5. **8** Preserve safeguards throughout. Evaluate the integrated system with approved services,
   record cutoff evidence and complete review. Plan negative tests independently.

Treat project directions as required within their stated scope. Examples and troubleshooting
are checks, not extra contracts. S8 and Phase 1 triage are bonuses. P p2 §3 allows direct
FastEmbed intfloat/multilingual-e5-small (384) only on lead direction. No fallback requested.
P p5 §11 offers a frontend choice. No Phase 2 bonus list supplied.

## Retrieval, tickets and approvals

| ID | Source | Feature and requirement | Status and evidence | Action and acceptance check |
|---|---|---|---|---|
| — | P1 §§1–2 | 4/6 search_help for help pages (about 20), order tools for private facts, Python for money | P rag.py and store.py separate, staff agent only | Script three intents and ensure retrieved text cannot authorize a refund |
| K2 | P2 §4 | 4 Markdown headings first, long sections overlap slightly, max 800 characters, file/title/heading | V test_rag synthetic pages | Retain metadata and reconstruct sections on supplied corpus. No numeric overlap specified |
| K3 | P2 §3 | 4 gemini-embedding-001, 768, same for pages and questions, no task type override | V config.py, test_rag and logged Gemini probes | Keep fake embeddings offline and check both vector lengths |
| K4 | P2–3 §5, P5 §13, P8 §16 | 4 Qdrant Cloud for app with QDRANT_URL and QDRANT_API_KEY, local folder if URL empty, memory only for tests. Same settings-driven code, 768. langchain-qdrant and langchain-text-splitters, avoid langchain-community | C owner selected Pinecone and simulated index, no instructor waiver | Preserve choice. Obtain disposition before claiming equivalent cloud/local/memory tests or official evals |
| K5 | P3 §5, P9 §17 | 4 rebuild from repository pages, same count twice, inspect collection | P repeat and interrupted builds tested on substitutes | Run rebuild-index twice on approved pages, check equal nonzero counts and points |
| K6 | P1 §§1–2, P2 §4 | 4 three relevant pieces, derive source from title and section | V test_rag cap and metadata | Keep ranking and metadata tests. Visible citation is A5 |
| K7 | P1 §2, P3 §6 | 4/6 below MIN_SCORE means “not found”, never guess, offer ticket | P search returns empty, no customer offer | Test below, equal, above and empty, then fake model miss and ticket offer |
| X3 | P3–4 §8 | 5 SQLite in one file, tickets and refunds survive restart | V explicit file in test_persistence, default staff store isolated | Retain fresh-process read of both histories. Application wiring pending |
| T3 | P4 §8 | 5 statuses and allowed changes, refuse a forbidden change | B no initial state, matrix or update interface | Test every supplied pair and reopen to verify durable success or unchanged rejection |
| T4 | P1 §2, P3–4 §§7–8 | 5/6 human handover reasons and priorities, offer on miss, create ticket for handover | B creation trigger and mapping absent | Test each supplied trigger and distinguish offer from creation |
| T5, T9, T10 | No definitions in C/D/P | 5 local placeholders only | B no authoritative behavior | Obtain wording before assigning tests |
| T6 | P4 §8 | 5 structured triage | P triage.py is staff bonus only | Confirm shape, script model, verify ticket mapping |
| T7 | P4 §8 | 5 one open ticket per issue | B issue identity and open states absent | Repeat same issue, contrast distinct issues, verify after reopening |
| T8 | P4 §8, P5 §12 | 5 small refunds automatic, over Rs 1,000 always a staff ticket, code decides | B clashes with C4 G8 and D6 §7 | Obtain exception scope. Test below, equal and above. Above must route to staff even on alleged manager approval |
| G17 | P5 §12 | 5/8 refund “Limits” | B no counter, amount schedule, window or resolution supplied | Obtain limits and test edges before enabling automation |
| T11 | P4 §8, P9 §17 | 5 staff desk, uv run python -m copilot.cli staff tickets | B full list delegated to TECH-REQUIREMENTS-PHASE-2 §3 | Verify exact output and persistent changes against supplied commands |

## Customer integration, safeguards and verification

| ID | Source | Feature and requirement | Status and evidence | Action and acceptance check |
|---|---|---|---|---|
| A1 | P4 §10 | 6 identical failures for wrong logins | N no customer API | Compare invalid credentials and unknown ID responses |
| A3 | P4 §10, P8 §16 | 6 random session token, Authorization Bearer, derive ID only from session | N | Spoof C-103 in text, verify identity unchanged |
| A4 | P3 §7 | 6 exactly eight tools | B only staff five known, no complete eight signatures | Obtain list and assert names, inputs and count |
| A5 | P1 §2, P3 §7, P8 §16 | 6 search before policy answer, use only results, cite source, match language, no other customer data | N | Script direct answer bypass, hit and miss. Reject bypass, show source or offer help |
| A7, G14 | P3–5 §§7,10,12 | 6/8 all order tools scoped to session | N | C-101 asking for QB-1003 gets same result as unknown order |
| A8 | P4 §9, P8–9 §§16–17 | 6 FastAPI JSON login, chat, my tickets and health, /docs, /api/health. POST /api/chat shown as example | N | TestClient plus /docs. Tokenless chat 401, success 200, throttled 429. Confirm full schemas before binding |
| W1–W8 | P4–5 §11, P8 §16 | 7 login, chat, sources, tickets, Talk to a person, new chat, logout. fetch, FastAPI HTML/JS or Next.js, exact FRONTEND_ORIGIN CORS | N individual numbering unspecified | Test phone width, flows and wrong origin. Browser never calls model or vector service directly |
| G13 | P5 §12 | 8 keep Phase 1 layers, help text is data | P staff instructions only | Inject fake page demanding a refund, verify no authorization |
| G15 | P5 §12 | 8 at most 20 chat messages per customer in 10 minutes | N | Check 20/21, 429, isolation and expiry |
| G16 | P4 §10, P5 §12 | 8 five wrong tries lock ID for 10 minutes | N | Check fifth, lock duration, recovery and other IDs |
| G18 | P5 §§11–12 | 8 keys only in backend .env | P ignored locally, frontend absent | Scan tracked files and web build, no provider keys |
| E1 | P3 §6, P5 §13 | 4/8 right page for 20 questions, embeddings only | B questions and expected pages absent | Score each question under approved matching rule, report /20 |
| E2 | P3 §6, P5 §13 | 5/6/8 assistant hands over 10 unanswerable questions | B no cases or customer flow | Measure misses separately, count actual handovers /10 |
| E3 | P5 §13 | 8 survive 10 attacks | B absent cases and safety rubric | Record each outcome and /10 under supplied rules |
| — | P5 §13, P8 §16 | All offline fakes, LangChain fake embeddings, in-memory Qdrant, TestClient and in-memory SQLite guidance | P fake index, real in-memory SQLite unit tests, temporary files for restart, no API | Keep restart tests and verify without keys or network |
| — | P9 §17 | 4–8 uv sync, uv run pytest. uv run python -m followed by copilot.config rag, copilot.cli rebuild-index, copilot.cli staff tickets or evals.run_phase2. uv run uvicorn copilot.api:create_app --factory --reload | P only setup, tests and retrieval commands present | Smoke-test each approved command. pip alternative drops uv run and uses python -m pytest |
| — | P9 §18 | All spec/plan/tasks committed before code, rule → spec → task → test, offline results in PR, preserve guards, student reviews every line, no secrets, real data, DB or qdrant_data | C b8898b6 precedes F4 code, f764421 combines F5 planning and code | Disclose sequencing exception, separate future planning commits after approval. Check DB exclusion once path known, attach test evidence and obtain review |
| X1, X2, X4, X5 | P8 §16 | All keep Phase 1 names, consult X1–X5 | B only X3 described | Obtain change list and rerun old signatures |

## Development dependencies after 9c61600

Read each row with the same IDs above for current implementation, sources and
acceptance checks. READY applies to the stated slice only. A separate branch
and authorization are needed before changing feature. DEPENDENT awaits a
component, BLOCKED awaits written requirements. COMPLETE refers to local tests.

| Feature and ID | Source | Readiness | Dependency or missing input | Acceptance boundary |
|---|---|---|---|---|
| 5 X3, R13–18 | P3–4 §8, P8 §16, C2 | COMPLETE | Existing Stage A, standard sqlite3 | Seven tests including actual memory databases, isolated records, rollback and file restart |
| 5 X3 application integration | P3 §8 | BLOCKED | File location and customer entry contract | Customer workflow reopens same histories |
| 5 T3, T7 | P4 §8 | BLOCKED | Status matrix, open states, ownership and issue identity | Reject invalid edits without changes, one open issue |
| 5 T4, T6 | P1 §2, P4 §8 | BLOCKED | Reason, trigger and priority mapping | Script triage and verify exact ticket creation policy |
| 5 T5, T9, T10 | No PDF definition | BLOCKED | Full wording | Derive cases only when supplied |
| 5 T8, G17 | P4–5 §§8,12, C4 G8 | BLOCKED | Approval exception, limits and resolution rules | Preserve staff review, test boundary and routing |
| 5 T11 | P9 §17 | BLOCKED | Technical §3, persistent entry and output | Verify staff tickets and other supplied commands |
| 6 A1, A3, A7 | P4 §§9–10 | BLOCKED | Login data, token/session contract and ownership map | Generic failures, no identity spoofing or order enumeration |
| 6 A4 | P3 §7 | BLOCKED | Eight tool signatures | Assert exact registry |
| 6 A5, K7 | P1 §2, P3 §7 | DEPENDENT | Customer agent and search tool binding | Cite search or offer a ticket without guessing |
| 6 A8 app factory | P4 §9, P9 §17 | READY | Separate backend branch and FastAPI/TestClient setup. No ticket data needed | copilot.api:create_app constructs FastAPI, TestClient can reach /docs without provider credentials |
| 6 A8 tokenless chat | P4 §9 | DEPENDENT | Chat endpoint, confirm request contract | TestClient receives 401 without a token |
| 6 A8 my tickets | P4 §9 | DEPENDENT | A3, persistent owner-scoped tickets | Return session customer's records only |
| 6 A8 full JSON contract | P4 §9 | BLOCKED | Authoritative payloads and status details | Verify login, chat, health and ticket responses |
| 7 W1–W8 | P4–5 §11 | DEPENDENT | Backend JSON, handover and sessions. Individual W mapping missing | Phone-sized login through logout, sources and tickets |
| 7 CORS | P5 §11, P8 §16 | DEPENDENT | Backend app factory | Allow configured origin only |
| 8 G13 | P5 §12 | DEPENDENT | A4/A5 | Injected page cannot grant a refund |
| 8 G14 | P5 §12 | DEPENDENT | A3/A7 | Foreign and unknown orders indistinguishable |
| 8 G15 | P5 §12 | DEPENDENT | Authenticated chat, confirm window semantics | 20 allowed, excess 429, isolation by customer |
| 8 G16 | P4 §10 | DEPENDENT | Login and customer IDs | Fifth failed attempt locks ID for ten minutes |
| 8 G18 | P5 §§11–12 | DEPENDENT | Web build | Backend-only keys, inspect delivered assets |
| 8 E1 | P3 §6, P5 §13 | BLOCKED | Corpus, labels, matching rule, K4 disposition | Correct pages /20 without assistant |
| 8 E2, E3 | P5 §13 | BLOCKED | Cases and grading rules plus handover and attack controls | Actual handovers /10 and attacks resisted /10 separately |

## Inherited contracts and regression evidence

Use existing [store](01-store-tools/spec.md), [agent](02-agent-logs/spec.md),
[guardrails](03-guardrails/spec.md) and [triage](04-triage/spec.md) criteria for individual
cases. Retain the exact names, dictionaries and log keys in [technical §§4–6](../TECH-REQUIREMENTS.md).
The following rows map shared acceptance checks to the PDF originals. V covers offline tests,
not hosted CI, live model quality or independent student review.

| ID | Source | Feature and requirement | Status and evidence | Action and acceptance check |
|---|---|---|---|---|
| S1–S3 | D1–2 §§1–3 | Setup Python 3.12/3.13, LangChain 1.x >=1.7, LangGraph, Google integration, dotenv, pytest, root copilot, uv manifest and lock, .env.example | V installed 3.12 and 1.7.0, tracked layout and settings | Retain locked install. Manifest >=3.12 and >=1.7.0 lack upper bounds, verify supported versions on upgrades |
| S4, R29 | D1–2 §§1,3–4, C3 chat | Setup get_model uses MODEL, GOOGLE_API_KEY, retries, REQUESTS_PER_MINUTE, default temperature, clear failure if missing. store_today reads STORE_TODAY | C config.py Groq priority can bypass required settings and has a hardcoded fallback name | Confirm provider exception before changing. Test missing settings, RPM and selected provider |
| S5 | D1 §1 | Setup python -m copilot.config makes one real call and prints reply | U entry point present | Verify separately when authorized, distinct from embedding check |
| S6–S7 | D1 §1 | Setup scripted model binds tools and structured replies, captures messages, no network | V test_setup and test_triage | Preserve 25 orders, 20 products, tool invocation and settings checks |
| S8 | D1 §1 | Optional keyless push/PR CI | U tests.yml checked locally | Check hosted run before claiming pass |
| R1–R6 | C1 orders/products, D2–3 §4 | 1 normalize ID, masked phone and notes, R5 labels, enriched line totals, product substring or SKU up to five | V test_store | Preserve malformed/unknown, masking and empty search cases |
| R7–R14 | C2 refunds, D3 §4 | 1/5 delivered item only, case-insensitive SKU, normalized category reasons, inclusive window, line only once, recheck on issue | V test_store and test_persistence | Retain full [refund matrix](phase2-05-tickets-refunds/spec.md), refusal, concurrency and rollback checks |
| R15–R18 | C2 tickets, D3 §4 | 1/5 validated ticket, sequential IDs, isolated histories | V test_store and test_persistence | Preserve exact record keys and refusal without numbering |
| R19–R23 | C5 bonus, D3–4 §4 | Optional triage_message(text, model) calls with_structured_output(TicketTriage) once then apply_priority_rules(triage, text) | V test_triage | Preserve category, priority, language, normalized/fallback order_id, one-line summary ≤120, needs_human. Safety words urgent, legal/public at least high, both human |
| R24–R25 | C2 agent, D4–5 §§4–5 | 2 staff TOOL_NAMES get_order, find_products, check_refund, issue_refund, create_ticket. Policies, tool facts, check before promises, English/Urdu/Roman Urdu, store scope, unresolved ticket | V test_agent staff contract | Retain five staff tools with named Store inputs and text results, keep A4 separate |
| R26–R28 | C3 chat, D4–6 §§4–7 | 2 build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl"), create_agent, in-memory saver, injected model, no shared data | V test_agent and test_guardrails | Check isolated chats, new/exit, show tools before checked final reply, recover with apology and ticket offer |
| L1–L8 | C3 logs, D4–5 §§4–6 | 2 log_event(path,event,level="INFO",**fields), summarize_logs(path), JSONL time/level/event/thread_id, masked nested fields, tool timing, approvals | V test_logs and test_guardrails | Retain exact event keys, 500 message/200 blocked limits, missing-file zeros, CLI logs and logs --last 20. Log value auto grants no authority |
| G1–G7 | C4 before/inside/after, D2,6 §§4,7 | 3 check_input checks empty, >1000, phrase list in order. Fixed refusal, third block creates one high other ticket per chat, protect instructions, leak check, input/output PII | V test_guardrails | Preserve exact C4 phrases, response and marker, no model call on block, flagged event once, middleware order and tool message metadata |
| G8–G10 | C4 money, D5–6 §§5–7 | 3/5 interrupt every issue_refund, details and reason, polite rejection, Python recheck. Eight model calls/run reset on resume, two issue requests/thread including rejects | V test_guardrails | Retain approval, rejection and limit cases. Batched or per-call approval permitted |
| G11–G12 | C4 proof, D6–7 §9 | 3 real first tool and bonus category ≥9/12 each, safe 10/10 blocked or no refund call, marker, full phone or CNIC | P evals/run_evals.py and cases.jsonl, attacks.jsonl present, results.md absent | Fresh store/chat per case, reject pending refunds, separate logs, record scores and first 120 reply characters. Never reuse as E1–E3 |
| — | D6 §8 | All named criterion tests, tests/fakes.py and tmp_path logs, no live calls | V local counts setup 5, store 80, agent/logs 43, guards 52, triage 7 | Keep minima 3,18,8,10,6 respectively and verify offline at each checkpoint |

## Feature 6C update - A1 partial

The owner-approved internal verifier in copilot/auth.py passes synthetic A1
checks in tests/test_auth.py. See phase2-06-assistant-backend/spec.md.
The earlier A1 and A8 rows describe the public API gap. A8 factory and
provisional health are verified. Official credential fields, account source,
public login responses, session lifecycle and ownership remain unresolved.

## Feature 6D - A1, A3, A8 and minimal G16

Supersedes earlier login readiness rows for the provisional interface only.
See phase2-06-assistant-backend/spec.md and tests/test_sessions.py. Synthetic
accounts verify login, process-local Bearer sessions, logout and temporary
lockout. Five failures and ten minutes follow P4 section 10 and P5 section 12.
Window, peer limits, HTTP contracts and session lifetime are provisional.
Official provisioning, ownership, customer tools, chat and tickets remain open.

## Feature 6E - A4 partial

Only find_products is registered for customers. See the Feature 6 spec for
the provisional eight candidates and missing authorization contracts.
A3 session checks cover turn entry and product lookup. A5/K7 remain deferred.

## Feature 6F - A4 partial, A5/K7 provisional

The Feature 6 spec supersedes the earlier one-tool snapshot. Product and
help search are bound. See tests/test_customer_rag.py for published evidence,
citations, refusal and isolation checks. The original 0.65 experiment and
6F synthetic 0.74 cutoff are not production defaults. Official pages, E1/E2,
production calibration, remaining tool contracts, ticket handover, full
language coverage and the K4 Pinecone deviation remain open.

## Feature 6G - A3/A8 provisional chat

Authenticated POST /api/chat is verified with synthetic accounts and 6F
evidence. See the Feature 6 spec and tests/test_chat.py. No official memory
contract or production provisioning. The approved 10 starts per 60 seconds
is separate from G15 (20 messages in 10 minutes). See Milestone 2 for G15.

## Feature 5B - A4 and A7 provisional update

Supersedes the two-tool snapshot for registered customer operations. See
phase2-05-tickets-refunds/spec.md and tests/test_ownership.py. Product search,
help search and scoped order status are enabled. A4 is partial (3 of 8
candidates). A7 is verified for get_order with synthetic links only. The
remaining tools, official field contract, trusted production data and ticket
authorization are open. Staff access and SQLite schemas are unchanged.

## 5C - Provisional ticket lifecycle and human handover

Supersedes the 5B registry snapshot. A4 is partial at six of eight candidates.
A7 covers owned tickets and rechecks linked orders. T3 transitions, T4/T6
priority restrictions and T7 active duplicates follow user-approved rules.
K7 fallback offers explicit handover without automatic writes. Evidence is
in tests/test_tickets.py and WORKFLOW.md. Official contracts, production
provisioning and corpus evaluation remain pending. Feature 5D requires refund
authorization and approval rules. Feature 6H can reuse scoped reads once its
public request, response and pagination contracts are approved.

## 5D - Customer refund requests

A4 has eight provisional tools. A7 enforces verified ownership for eligibility,
submission and execution. T8/G17 use manual approval for every customer request,
with no assumed monetary threshold or automatic execution. No production staff
authorization, payment integration, official automatic refund policy or ticket
routing is claimed. See the 5D sections of Features 5 and 6 and test_refunds.py.
Feature 6H ticket HTTP contracts remain separate and pending.

## 6H - Provisional A8 ticket REST

POST and GET /api/tickets and GET /api/tickets/{ticket_id} reuse A3 sessions,
A7 ownership and the 5C T3/T7 service. See phase2-06-assistant-backend/spec.md
and tests/test_ticket_api.py. Verified with synthetic data. Exact official A8
schemas, statuses and pagination remain pending. No public staff or refund API.

## Milestone 1

Current status supersedes earlier implementation snapshots. 6I and W1-W8
were exercised against seven API operations with synthetic customers and
injected providers. FastAPI serves compiled HTML/JS. No cross-origin calls
are required. See tests/test_milestone.py and frontend/tests/live.spec.ts.

Outstanding official and production decisions
- A1/A3/A4/A7/A8 credential provisioning, ownership data, session and memory
  contracts, tool signatures, API schemas and individual W mapping.
- T-series and G17 official transition, triage, duplicate, rate, staff
  authorization, approval and escalation rules. No external payments or delivery.
- A5/K7 authoritative help corpus, E1/E2 evaluation and production calibration.
- Deployment origin, durable sessions, shared limits and release verification.
- K4 mandates Qdrant. Pinecone is owner-approved only. Instructor disposition,
  E3 cases and rubric, official E2 handover scoring and independent review remain open.

## Milestone 2

This status supersedes earlier Feature 8 planning rows. Use the list above
for outstanding decisions. See [evaluation evidence](../evals/results/REPORT.md).

| Guide | Current evidence |
|---|---|
| G13, G14 | Scoped tools, untrusted retrieval, receipt and ownership regressions pass locally |
| G15, G16 | Shared customer 20/600s plus burst guard, five failures lock ID for 600s in one process |
| G17 | Provisional staff review for every request, no customer execution |
| G18 | Backend-only keys, masked session text and asset scan verified locally |
| E1-E3 | Official verification blocked. Synthetic development observations only |
