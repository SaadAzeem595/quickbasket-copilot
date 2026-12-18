# Spec: Support chat and masked logs

- Feature: 02-agent-logs
- Status: Checked (independent staff walkthrough pending)

## 1. Goal

Support chat and masked logs for QuickBasket staff handling fictional customer conversations.

## 2. User stories

- As a customer, I want my details protected when I request support.
- As a supervisor, I want to trace decisions and review problems without exposing private information.

## 3. Rules

- R24 — Expose the five contracted tools only.
- R25 — Use policies, date and customer language. Check facts and refunds with tools, stay on topic and escalate unresolved issues.
- R26 — Keep memory per chat.
- R27 — Stream tool names and show checked replies. Support new and exit.
- R28 — Recover from tool errors with an apology and ticket offer.
- R29 — Read model and key from settings.
- L1 — Use one JSON object per line.
- L2 — Include ISO time, level, event and chat ID.
- L3 — Record message, tool, approval, block, flag and error events with the specified levels.
- L4 — Mask recursive fields and keys. Limit message text to 500 characters.
- L5 — Include tool arguments, outcome and duration.
- L6 — Record staff decision and reason.
- L7 — Summarize all eight counters.
- L8 — Show summary or recent events.

## 4. Acceptance criteria

- R24-a — Given scripted order, search, eligibility and ticket calls, each returns store data. Issuance pauses.
- R25-a — Given a turn, the system message contains policies and the store date.
- R26-a — Given A, A, B, only the second A sees the first message.
- R27-a — Given a lookup, new and exit, print the step before the answer and change threads.
- R28-a — Given a failing lookup, return safe guidance and continue.
- R29-a — Given a configured model, chat uses it through the factory.
- L1-a — Two events produce two parseable records.
- L2-a — For chat A all message and tool events carry A.
- L3-a — Record inbound text with its original character count, tool details and checked outbound text.
- L3-b — When a tool raises, log an ERROR and a failed call.
- L4-b — Mask before truncating text to 500 characters. Only inbound messages require chars.
- L4-a — Given nested phone text and a long reply, redact and truncate.
- L5-a — A lookup logs its arguments, success and nonnegative milliseconds.
- L6-a — When staff reject, write the decision and reason.
- L7-a — A missing file returns zero counts. Mixed events update the correct counters.
- L8-a — Given two events and --last 1, print only the latest.

## 5. Edge cases

Check separate chat IDs, repeated calls, missing records and refusals before accepting success paths.

## 6. Not included

Real payments, persistent customer records and external messaging.

## 7. Questions and client answers

| Question | Client answer |
|---|---|
| Can chat messages authorize a refund? | G8 requires a staff decision. |

## 8. Change log

- 2026-12-17 — Initial AI-assisted rebuild from the client brief.
