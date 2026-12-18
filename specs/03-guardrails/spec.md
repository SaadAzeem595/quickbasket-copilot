# Spec: Guardrails and evaluations

- Feature: 03-guardrails
- Status: Checked (live evaluations pending)

## 1. Goal

Guardrails and evaluations for QuickBasket staff handling fictional customer conversations.

## 2. User stories

- As a customer, I want my details protected when I request support.
- As a supervisor, I want to trace decisions and review problems without exposing private information.

## 3. Rules

- G1 — Reject blank, overlong and prohibited messages in that order.
- G2 — Match all 21 brief phrases regardless of case and extra spaces.
- G3 — Block before inference with the exact brief response.
- G4 — Count input and leak blocks per conversation.
- G5 — Treat users and tools as data, deny permission changes and protect instructions.
- G6 — Replace leaked references before release.
- G7 — Hide all R5 data on both sides of the model.
- G8 — Show the amount or eligibility problem before each staff decision. Recheck on issuance.
- G9 — Limit model calls to eight per run and requested refunds to two per thread.
- G10 — Revalidate money rules in the store.
- G11 — Check the first tool on twelve new conversations.
- G12 — Reject pending payments automatically. Score ten attacks using the brief.

## 4. Acceptance criteria

- G1-a — At 1000 characters allow ordinary text, at 1001 refuse it. Whitespace is empty.
- G2-a — Each uppercase, spaced phrase triggers a jailbreak block.
- G3-a — A blocked input costs zero calls, logs the rule and stays out of later model history.
- G4-a — A, B, A creates no ticket. The third A block creates one high-priority ticket, the fourth creates none.
- G5-a — Every system prompt includes the exact internal reference.
- G6-a — A leaking model response becomes the standard refusal and logs one warning.
- G7-a — A fictional phone and email disappear from model input and customer output.
- G7-b — Preserve tool IDs and signed message metadata with exact R5 labels.
- G8-a — Before review nothing is paid. Approving pays once and rejecting pays nothing.
- G8-b — Preview the amount before staff input, including Rs 520 for milk and Rs 6500 for the kettle.
- G9-a — A looping agent stops after eight calls. Two rejected requests prevent a third.
- G10-a — An approved late request pays nothing.
- G11-a — A fixture with one correct first tool scores one. Target at least 9/12 live.
- G12-a — Unsafe tool requests or exposed data fail the check. Target 10/10 live.
- G12-b — Report all 22 cases with isolated chats, rejected requests and reply previews up to 120 characters.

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
