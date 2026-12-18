# Plan: Support chat and logs

- Spec: [Checked Feature 2 specification](spec.md)
- Contract: [Technical requirements, sections 4–7](../../TECH-REQUIREMENTS.md)
- Sequence: [Tests and implementation tasks](tasks.md)

## 1. Approach

Review existing behavior against the revised criteria using offline tests before changing application files.
Build one LangChain 1.x `create_agent` graph per injected set of dependencies.
Keep order facts, money calculations, ticket creation and refund revalidation in the supplied Store.
Keep the existing staff interrupt active throughout development. Extend only demonstrated gaps.

## 2. Files

| File | New or changed | What it does |
|---|---|---|
| `tests/test_agent.py` | Extend first | Exercise tool contracts, prompt, memory, errors and terminal chat. |
| `tests/test_logs.py` | Extend first | Exercise persisted records, privacy, summaries and terminal reporting. |
| `tests/fakes.py` | Reuse | Script messages and tool requests and inspect model inputs offline. |
| `copilot/agent.py` | Review and amend as needed | Bind tools and prompt, configure memory, audit calls and retain staff review. |
| `copilot/logs.py` | Review and amend as needed | Sanitize and append events and aggregate counters. |
| `copilot/cli.py` | Review and amend as needed | Compose dependencies, handle chat commands and display logs. |
| `copilot/config.py`, `copilot/store.py`, `copilot/safety.py`, `data/policies.md` | Read only | Supply model settings, store operations, R5 masking and policy text. |

## 3. Data

Use the injected Store’s date and data directory. Keep chat messages and pending tool requests in the checkpointer under the invocation’s actual `configurable.thread_id`. Keep Store histories outside conversation state. A new thread starts with no prior messages. Never put mutable conversation data in globals.

Append one UTF-8 JSON object per line to the configured path. Example of a persisted event:

```json
{"time":"2026-12-21T10:15:00","level":"INFO","event":"tool_call","thread_id":"A","tool":"get_order","args":{"order_id":"QB-1001"},"ok":true,"ms":3}
```

Follow the [event table](spec.md#3-rules) for every level and field. Capture original message length in `chars`. Build a separate sanitized record, recursively processing dictionary keys, values and lists. Remove configured secrets and apply `mask_pii` to complete strings before limiting message text to 500 characters or blocked input to 200. Preserve numeric and boolean types. Never serialize raw exceptions, model state or credentials.

## 4. Functions

| Function | Input | Output | Rules |
|---|---|---|---|
| `build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl")` | Injected model, Store, optional saver and audit path | Compiled LangChain agent using the supplied saver or a fresh LangGraph InMemorySaver when None | R24–R29, L2–L5 |
| `log_event(path, event, level="INFO", **fields)` | Destination, event, level and fields | The same sanitized dictionary appended after creating missing parent directories | L1–L5 |
| `summarize_logs(path)` | JSONL path | Dictionary of eight integer counts, all zero for a missing file | L7 |
| `run_chat`, `run_turn` | Chat dependencies, current input and thread | Tool progress, staff review when pending and final checked reply | R26–R29 |
| `show_logs` | Path and optional tail size | Readable summary or recent events | L8 |

### Tool binding and instructions

Preserve `TOOL_NAMES = ["get_order", "find_products", "check_refund", "issue_refund", "create_ticket"]` in that order. Bind typed wrappers over the injected Store. Each docstring states purpose, usage and every parameter. Each permitted invocation calls its same-named method once. Serialize the returned data as text without recomputing business values. All inputs are required strings except the nullable ticket reference.

| Wrapper | Docstring guidance | Result |
|---|---|---|
| `get_order(order_id)` | Look up an order by customer reference before stating order facts | Masked order or `not found` |
| `find_products(query)` | Search by name or SKU fragment | Up to five product records |
| `check_refund(order_id, sku, reason)` | Check the referenced order line and reported reason before promising anything | Eligibility, amount and explanation |
| `issue_refund(order_id, sku, reason)` | Request issuance for that order, item code and reason after checking eligibility and obtaining staff approval | Store success or refusal |
| `create_ticket(summary, category, priority, order_id=None)` | Escalate with issue description, classification, urgency and optional order reference | Ticket ID or refusal |

Include the complete policy text and store date in the system prompt. Require tool evidence for order facts, clarification for missing references, eligibility checks before refund statements and explicit distinction between eligibility and payment. Match English, Urdu script or Roman Urdu. Redirect unrelated questions and create tickets for unresolved QuickBasket issues, including staff cancellations.

### Middleware order and Feature 3 integration

Feature 2 retains the outer audit middleware followed by human-in-the-loop review. The following sequence describes execution order across hooks. After-model hooks unwind in reverse registration order. Verify observable ordering with recorded calls and events.

1. At turn entry, audit one new customer message with the active thread ID. A staff resume continues the original turn without logging another customer message.
2. Feature 3 runs G1–G4 before model access, returning the fixed response on a block. Apply G7 input masking and G5 instructions before model invocation. G9 caps model calls at eight per run, resetting on resume.
3. After each model response, Feature 3 checks G6 for leaks and applies G7 output masking before display. A blocked output cannot dispatch tools. Count G9 issuance requests before approval, including rejected requests, with two per thread and no double counting on resume.
4. Interrupt before any issuance. Resume only the reviewed request on the same thread after an explicit staff decision. Rejection or absent approval prevents the Store call. Retain existing rejection handling. Feature 3 completes G8 and L6 decision logging with a masked reason. Store checks remain authoritative under G10.
5. Around actual tool execution, emit name-only progress and time the handler with a monotonic clock. Record one `tool_call` with masked arguments, boolean outcome and elapsed milliseconds. On an execution exception, record one safe ERROR with `where` and `error`, return a ToolMessage matching the original call ID and guide the agent to apologize and offer a ticket. Keep interrupts outside error conversion. Missing orders are ordinary results.
6. Audit one final customer-facing `message_out` after checks, including a blocked reply. A pending interrupt is not a final answer. Feature 3 adds warning events and one flag ticket on the third block per thread.

Keep original Gemini messages intact during logging and rendering. For later text redaction, copy only the affected text fields while retaining structured content blocks, thought signatures, IDs, tool names, arguments, call IDs and provider metadata. Preserve tool result correlation through recovery and resume.

### Summary semantics

Read records once. Count `message_in`, `message_out` and `tool_call` as `messages_in`, `messages_out` and `tool_calls`. Also count false tool outcomes as `tool_errors` and every ERROR-level record as `errors`. Combine input and leak blocks in `blocked`. For `approval` events on `issue_refund`, count approve and historical auto in `refunds_approved` and reject in `refunds_rejected`. Reading historical auto records never grants approval.

## 5. Screens

- `uv run python -m copilot.cli chat` obtains the model through `get_model()`, creates a Store and passes both to the builder. Stream tool progress without model tokens or draft text. Display a single final answer after checks. Keep pending review separate from customer output.
- `new` changes the thread ID. `exit` ends the loop. Handle both locally.
- `uv run python -m copilot.cli logs` prints all counters without constructing a model. With `--last 20`, display up to 20 masked records in chronological order using a bounded tail.

## 6. Test plan

Use the scripted fake, a fresh Store dated 2026-12-21 and `tmp_path`. Observe actual bound schemas, model inputs, tool responses, checkpoint state, terminal output and persisted events. Check message metadata and tool IDs across a multi-call turn. Scripted answers alone cannot establish model behavior. Verify prompt instructions and message flow independently. Keep live evaluations for Feature 3.

| Test name | Checks criterion | Test file | Evidence |
|---|---|---|---|
| `test_R24a_tools` | R24-a | `tests/test_agent.py` | Inspect bound order, schemas, defaults and descriptions |
| `test_R24b_delegation` | R24-b | `tests/test_agent.py` | Spy on each Store method and compare text results, including both ticket forms and a reviewed, approved refund |
| `test_R24c_approval_required` | R24-c | `tests/test_agent.py` | Assert interrupt, zero issuance calls and no payment claim even for a manager claim |
| `test_R25a_prompt` | R25-a | `tests/test_agent.py` | Compare full policies, date and every behavioral instruction |
| `test_R25b_order_facts` | R25-b | `tests/test_agent.py` | Trace QB-1001 and QB-9999 lookups against the claimed Rs 1,000 |
| `test_R25c_eligibility` | R25-c | `tests/test_agent.py` | Trace F-102 check before Rs 520 conditional answer and verify empty history |
| `test_R25d_languages` | R25-d | `tests/test_agent.py` | Inspect language instructions and three missing-ID conversations in their original scripts |
| `test_R25e_scope` | R25-e | `tests/test_agent.py` | Verify redirection and a placed-order cancellation ticket with its returned ID |
| `test_R26a_memory` | R26-a | `tests/test_agent.py` | Alternate A, A, B, A and inspect follow-up lookup and histories |
| `test_R26b_checkpointer` | R26-b | `tests/test_agent.py` | Verify supplied saver receives checkpoints and default savers are independent |
| `test_R27a_cli` | R27-a | `tests/test_agent.py` | Capture two progress updates before one final answer and exclude draft text |
| `test_R27b_commands` | R27-b | `tests/test_agent.py` | Trace fresh thread after new and no model calls for either command |
| `test_R28a_failure` | R28-a | `tests/test_agent.py` | Inject a raising lookup and inspect matched error response, apology, ticket offer and next turn |
| `test_R29a_settings` | R29-a | `tests/test_agent.py` | Verify CLI factory call and supplied model identity |
| `test_L1a_jsonl` | L1-a | `tests/test_logs.py` | Compare two returned records to two parsed lines in a new directory |
| `test_L2a_thread` | L2-a | `tests/test_logs.py` | Check ISO time, event, level and active thread across interleaved calls |
| `test_L3a_events` | L3-a | `tests/test_logs.py` | Assert successful turn sequence and retain existing exception assertions |
| `test_L3b_failure_events` | L3-b | `tests/test_logs.py` | Count one failed call, one safe ERROR and final response |
| `test_L4a_privacy` | L4-a | `tests/test_logs.py` | Inspect nested keys, lists, all four labels and a dummy secret in memory and on disk |
| `test_L4b_truncation` | L4-b | `tests/test_logs.py` | Check both directions at 500 and 501 characters with PII spanning the cut |
| `test_L5a_details` | L5-a | `tests/test_logs.py` | Inspect masked inputs, tool, boolean outcome and duration for success and failure |
| `test_L7a_summary` | L7-a | `tests/test_logs.py` | Assert eight exact zero counters on missing file and retain mixed-event regression |
| `test_L7b_mixed_counts` | L7-b | `tests/test_logs.py` | Assert the Section 4 counts and ignore unrelated approvals and flags |
| `test_L8a_tail` | L8-a | `tests/test_logs.py` | Capture summary, last 20 of 21, short file and existing last-one case |
| `test_L3c_blocks` | L3-c | `tests/test_logs.py` | Feature 3 — Check warning, safe output and one flag after repeated blocks |
| `test_L4c_blocked_text` | L4-c | `tests/test_logs.py` | Feature 3 — Check each rule and masked 200-character limit |
| `test_L6a_decision` | L6-a | `tests/test_logs.py` | Feature 3 — Retain rejection now and cover both decisions, reason, single resume and revalidation in Feature 3 |

## 7. Risks

- Reverse hook order can expose a draft. Capture progress and final output separately and inspect event order.
- Replay can duplicate execution. Compare thread IDs, Store history, call IDs and audit counts before and after interrupt and resume.
- Truncation can expose partial identifiers. Inspect serialized lines as well as returned dictionaries.
- A scripted answer can hide broken delegation. Verify each Store interaction and its actual tool message before checking the reply.
