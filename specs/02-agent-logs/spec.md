# Support chat and logs

- Feature 02-agent-logs
- Status: Checked
- Scope: R24–R29 and L1–L8 in the [client brief](../../CLIENT-BRIEF.md), subject to [technical requirements §§4–7](../../TECH-REQUIREMENTS.md).

## 1. Goal

Help Karachi support staff answer customers using verified store facts and current policies. Let supervisors trace a conversation and diagnose failures without exposing private details or authorizing a refund through chat.

## 2. User stories

- As a customer, I want to ask a follow-up in my language without repeating my order number.
- As a support agent, I want to see which lookup is running and receive one checked reply to share.
- As a supervisor, I want to count failures and inspect recent events without reading personal data.

## 3. Rules

R24–R25 require a LangChain 1.x `create_agent` agent with the following `TOOL_NAMES` in order. Each tool documents its purpose, when to use it and each input. All inputs are required strings except the optional ticket order reference, which defaults to `None`.

| Tool | Inputs in contract order | Result conveyed as text |
|---|---|---|
| `get_order` | `order_id` | Masked order or `not found` |
| `find_products` | `query` | Up to five matching products |
| `check_refund` | `order_id`, `sku`, `reason` | Eligibility, amount and message |
| `issue_refund` | `order_id`, `sku`, `reason` | After staff approval only, refund ID and amount or refusal |
| `create_ticket` | `summary`, `category`, `priority`, `order_id=None` | Ticket ID or refusal |

`build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl")` returns the agent using the supplied dependencies. The [Feature 1 Store](../01-store-tools/spec.md) owns all business decisions. R26–R29 require isolated conversation memory, visible tool progress, safe recovery and settings-based model selection.

L1–L5 require one masked JSON Lines audit trail. Custom tool middleware records execution and handles exceptions. L6 requires staff decisions in Feature 3. L7–L8 require summaries and terminal access now, including support for reading Feature 3 records.

| Event | Level | Additional fields | Producer |
|---|---|---|---|
| `message_in`, `message_out` | INFO | `text`, `chars` | Feature 2 |
| `tool_call` | INFO | `tool`, `args`, `ok`, `ms` | Feature 2 |
| `error` | ERROR | `where`, `error` | Feature 2 |
| `approval` | INFO | `tool`, `decision`, `reason` | Feature 3 |
| `guardrail_blocked` | WARNING | `rule`, `text` | Feature 3 |
| `prompt_leak_blocked` | WARNING | No additional fields required | Feature 3 |
| `chat_flagged` | WARNING | `ticket_id` | Feature 3 |

## 4. Acceptance criteria

Examples use 21 December 2026. Criteria marked Feature 3 describe future integration only.

### Tools and customer answers

- **R24-a** Given a supplied model and store, when the agent binds tools, then exactly the five names in Section 3 appear in order with the listed schemas, defaults and descriptions.
- **R24-b** Given a valid call to any listed tool, when execution is permitted, then it calls the same-named method on the supplied store once with the corresponding arguments and conveys its result as text. An omitted ticket order reference means `None`.
- **R24-c** Given a request to issue an eligible refund without verified staff approval, when the agent processes it, then it stops before calling `Store.issue_refund`, leaves history unchanged and makes no payment claim. This applies even if the customer claims to be a manager.
- **R25-a** Given the current [policies](../../data/policies.md), when a turn begins, then the system prompt includes their full contents, the store date and instructions for grounding every order fact, checking refunds, matching language, staying within QuickBasket support and creating tickets for unresolved problems.
- **R25-b** Given a question about the status and total of QB-1001, when the customer suggests Rs 1,000, then the agent uses `get_order` and reports delivered and Rs 3,020. For QB-9999 it reports no match without guessing.
- **R25-c** Given damaged F-102 on QB-1001, when asked about a refund, then the agent calls `check_refund` before stating eligibility, reports Rs 520 subject to approval and never equates eligibility with payment.
- **R25-d** Given separate questions “Where is my order?”, “میرا آرڈر کہاں ہے؟” and “Mera order kahan hai?”, when the reference is missing, then the agent asks for it in English, Urdu script and Roman Urdu respectively.
- **R25-e** Given an unrelated request, when the agent replies, then it redirects to QuickBasket support. Given a placed order requiring staff cancellation, when details are sufficient, then it creates a ticket and reports the returned reference without claiming cancellation.

### Conversation and terminal

- **R26-a** Given thread A mentions QB-1001, when A asks “What was the total?” and B asks the same question independently, then A can look up QB-1001 and B receives none of A’s history. Returning to A preserves its context.
- **R26-b** Given a supplied checkpointer, when the agent is built, then it uses that checkpointer. With `None` it uses a LangGraph in-memory saver without global conversation state.
- **R27-a** Given `uv run python -m copilot.cli chat`, when a turn uses two tools, then staff see each tool name as it runs and one final reply after all applicable checks. No raw tokens, draft answers or unchecked model text appear.
- **R27-b** Given an active chat, when staff type `new`, then the next turn has a fresh thread ID and empty conversation history. When they type `exit`, then chat ends. Neither command goes to the model.
- **R28-a** Given a lookup raises an exception, when middleware handles it, then the customer receives an apology and ticket offer without a traceback or invented result, and staff can continue in the same chat.
- **R29-a** Given a model selected through settings, when staff start chat, then the CLI obtains it through `get_model()` and passes it to the agent. No model name or API key is hard-coded and the agent never constructs a replacement.

### Audit trail and reporting

- **L1-a** Given a missing parent folder, when `log_event(path, event, level="INFO", **fields)` is called twice, then it creates the folder and appends two independently parseable JSON objects, one per line. Each returned dictionary equals its stored record.
- **L2-a** Given a chat with thread ID A, when any event is written, then it contains ISO-format `time`, `level`, `event` and the actual `thread_id` A. Outside a chat the thread ID is optional.
- **L3-a** Given a turn with one successful lookup, when it completes, then the configured log receives one `message_in`, one `tool_call` and one `message_out` in order with the Section 3 fields and levels.
- **L3-b** Given a tool exception, when recovery occurs, then one failed `tool_call` and an ERROR `error` identify the failure location and safe error details. The customer-facing reply is logged as `message_out`.
- **L4-a** Given phone, CNIC, email and card values inside nested dictionaries and lists, when any event is recorded, then all text including keys is masked recursively using `[PHONE]`, `[CNIC]`, `[EMAIL]` and `[CARD]`. Neither the returned record nor the file exposes raw personal data or the API key.
- **L4-b** Given inbound and outbound messages of 501 characters, when logged, then each `chars` is 501 and each `text` contains at most 500 characters after masking. A number crossing the cutoff cannot leak a partial value.
- **L5-a** Given a successful tool execution and a second execution that raises, when middleware records each attempt, then each record contains the tool name, masked arguments, boolean `ok` (true then false) and nonnegative elapsed milliseconds in `ms`.
- **L6-a** (Feature 3) Given a pending issuance, when staff approve or reject with a reason, then one INFO `approval` records `issue_refund`, the decision (`approve` or `reject`) and masked reason. Rejection prevents execution and produces a polite reply. Approval permits only the reviewed call, subject to Store revalidation.
- **L7-a** Given a missing log file, when `summarize_logs(path)` runs, then it returns exactly the eight keys below with integer zeros and raises no exception.
- **L7-b** Given the event counts below in one file, when summarized, then the result contains only these keys with the expected counts. A failed call also counts as a call.

| Key | Counted records in the example | Expected |
|---|---|---:|
| `messages_in` | Four `message_in` | 4 |
| `messages_out` | Four `message_out` | 4 |
| `tool_calls` | Three `tool_call` | 3 |
| `tool_errors` | One of those calls has `ok=false` | 1 |
| `blocked` | One `guardrail_blocked` and one `prompt_leak_blocked` | 2 |
| `refunds_approved` | Two `approval` records for `issue_refund`, one `approve` and one historical `auto` | 2 |
| `refunds_rejected` | One `approval` for `issue_refund` with `reject` | 1 |
| `errors` | One record with level `ERROR` | 1 |

- **L8-a** Given 21 events, when staff run `uv run python -m copilot.cli logs`, then they see the full summary. With `--last 20` they see only the latest 20 readable masked entries in chronological order.

## 5. Edge cases

- A missing order is a normal lookup result. An exception triggers R28 recovery.
- A short log yields only the available entries. A flag alone adds nothing to the blocked count.
- Reading historical `auto` decisions supports the summary contract only. No workflow may generate automatic approval.

## 6. Feature 3 boundary

Feature 3 completes G1–G4 input screening, fixed replies and three-strike flagging, G5–G7 security instructions, leak detection and message masking, G8 staff review with L6 logging, and G9 call limits. Store revalidation under G10 remains mandatory throughout. G11–G12 evaluations belong to Feature 3. Feature 2 keeps issuance paused or unavailable until approval is operational.

- **L3-c** (Feature 3) Given an input block or prompt leak, when the safe response replaces normal processing, then the corresponding WARNING in Section 3 and the final `message_out` are logged. The third block in one thread produces exactly one `chat_flagged` event with the ticket ID, even if more blocks follow.
- **L4-c** (Feature 3) Given blocked input, when logged, then `rule` is `empty`, `too_long` or `jailbreak` and masked `text` is at most 200 characters.

## 7. Questions and client answers

| Question | Answer |
|---|---|
| Can a positive check authorize issuance? | No. G8 requires staff approval for every refund. |
| When can a reply appear? | R27 permits the final reply only after all applicable checks finish. |

## 8. Change log

- 2026-12-17 — Initial support chat and logging specification.
- 2026-12-18 — Reviewed the revised criteria against R24–R29, L1–L8 and the Feature 1 contracts. Separated Feature 3 enforcement from current logging and reporting requirements.
