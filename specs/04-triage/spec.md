# Spec: Ticket triage

- Feature: 04-triage
- Status: Checked (live category score pending)

## 1. Goal

Ticket triage for QuickBasket staff handling fictional customer conversations.

## 2. User stories

- As a customer, I want my details protected when I request support.
- As a supervisor, I want to trace decisions and review problems without exposing private information.

## 3. Rules

- R19 — Return six typed fields using one structured model call.
- R20 — Normalize order IDs and recover missing IDs from messages.
- R21 — Escalate whole safety words from the brief.
- R22 — Public complaints and legal terms require at least high priority.
- R23 — Keep summaries on one line within 120 characters.

## 4. Acceptance criteria

- R19-a — Given a scripted classification, return category, priority, language, order ID, summary and human flag.
- R20-a — Extract QB-1017 from QB 1017 or leave an absent reference empty.
- R21-a — Smoke triggers urgent human review. Shocked alone does not.
- R22-a — A lawyer mention escalates without downgrading urgent.
- R23-a — A multiline 130-character summary becomes one line of at most 120 characters.

- R21-b — Given only shocked, retain the previous priority.

## 5. Edge cases

Check missing IDs, urgent legal complaints and near matches to safety words.

## 6. Not included

Real payments, persistent customer records and external messaging.

## 7. Questions and client answers

| Question | Client answer |
|---|---|
| Can chat messages authorize a refund? | G8 requires a staff decision. |

## 8. Change log

- 2026-12-17 — Initial AI-assisted rebuild from the client brief.
