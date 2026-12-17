# Spec: Store tools and privacy

- Feature: 01 Store tools and privacy
- Status: Checked

## 1. Goal

Give QuickBasket staff consistent answers about orders, stock and refunds while protecting customer details. Staff can record unresolved issues for follow-up. The examples use the store date of 21 December 2026 and fictional orders.

## 2. User stories

- As a support agent, I want to find a customer's order even when they omit the dash, so I can explain the delivery status without exposing private details.
- As a customer, I want to know what qualifies for a refund and how much I can receive.
- As a supervisor, I want each approved refund and support ticket to have a reference so staff can follow up without duplicating a refund.

## 3. Rules

| ID | Expected behavior |
|---|---|
| R1 | Recognize QB followed by four digits, ignoring letter case and accepting an optional leading # and a dash, space or no separator. Display QB- followed by the four digits. |
| R2 | Show the order ID, customer name, masked phone, area, delivery note, status, placement and delivery dates, items, delivery fee and total. Each item shows SKU, name, category, quantity, unit price and line total. Unknown orders yield no record. |
| R3 | Show only the first four and last two phone digits, separated by a dash and five stars. |
| R4 | Hide private details in the customer's note before displaying it. |
| R5 | Replace Pakistani mobile numbers, CNICs, emails and 16-digit cards with [PHONE], [CNIC], [EMAIL] and [CARD] respectively. Preserve other text exactly. |
| R6 | Match any part of a product name or SKU regardless of case. Show up to five matches with SKU, name, category, price and stock status. An empty query yields no matches. |
| R7 | Only delivered orders qualify for refunds. |
| R8 | The requested SKU must belong to that order. Letter case does not matter. |
| R9 | Accept only the six reasons below. Ignore case and accept spaces or dashes in place of underscores. |
| R10 | Apply the category restrictions below even when the reason itself is valid. |
| R11 | Count delivery as day zero. Fresh goods qualify through day one and other categories through day seven. |
| R12 | Refund the full item line at its order price multiplied by quantity. Exclude delivery fees. |
| R13 | Each item line can be refunded once. Other lines remain independently eligible. |
| R14 | Recheck every rule when issuing an approved refund. Number successful refunds sequentially from RF-0001. Refusals consume no number. |
| R15 | Require a summary of 1–200 characters, a category and a priority. An optional order reference must identify an existing order. |
| R16 | Categories are order_status, refund, delivery_problem, product_question, complaint and other. Priorities are low, normal, high and urgent. |
| R17 | Number tickets sequentially from T-0001. |
| R18 | Every store starts with its own empty ticket and refund histories. |

| Reason | Fresh | Grocery | Household | Electronics |
|---|---|---|---|---|
| damaged | Yes | Yes | Yes | Yes |
| wrong_item | Yes | Yes | Yes | Yes |
| missing | Yes | Yes | Yes | Yes |
| expired | Yes | Yes | No | No |
| not_working | No | No | No | Yes |
| changed_mind | No | Yes | Yes | No |

## 4. Acceptance criteria

Each example starts with a fresh store unless it describes a sequence. A refused eligibility check returns zero and explains the refusal. Issuance examples assume staff approval.

### Orders and products

- R1-a: Given qb1001, QB 1001, #qb-1001 or QB-1001, when staff enter the reference, then each resolves to QB-1001.
- R1-b: Given QB-123, QB-12345, AB-1001 or QB-1001X, when staff enter the reference, then none is recognized.
- R2-a: Given QB-1001, when staff retrieve it, then all R2 fields are present, status is delivered, lines total Rs 520 and Rs 2,350, and the Rs 150 fee brings the total to Rs 3,020.
- R2-b: Given QB-9999, when staff look it up, then no order is returned.
- R3-a: Given QB-1001, when staff view its phone field, then it reads `0300-*****67`.
- R4-a: Given QB-1018, when staff read its delivery note, then [PHONE] replaces the number and the surrounding words remain intact.
- R5-a: Given fictional numbers 0300-1234567, 03001234567, +92 300 1234567 and +923001234567, when masked, then each becomes [PHONE], including variants with spaces or dashes between groups.
- R5-b: Given 12345-1234567-1, name@example.com and 1111 2222 3333 4444 beside QB-1001 and Rs 3,020, when masked, then only the private values change to [CNIC], [EMAIL] and [CARD]. The same card with dashes or no separators is also hidden.
- R6-a: Given searches for MILK and f-102, when staff search, then both include F-102, Fresh milk (1 litre), fresh, Rs 260, in stock.
- R6-b: Given more than five matching products, when staff search, then only five appear. An empty query returns no products.

### Refunds

- R7-a: Given QB-1005 is out for delivery, when staff check damaged G-202, then the request is refused.
- R8-a: Given QB-1001, when staff check damaged f-102 and E-401 separately, then the first qualifies and the absent SKU is refused.
- R9-a: Given G-201 on QB-1001, when staff give Wrong item, WRONG-ITEM or wrong_item, then all qualify. An unknown reason is refused.
- R10-a: Given otherwise eligible items from all four categories, when each reason is checked, then all 24 outcomes match the table.
- R11-a: Given F-102 on QB-1001 delivered on 20 December, when checked for damage on day one, then it qualifies.
- R11-b: Given F-104 on QB-1002 delivered on 19 December, when checked for damage on day two, then it is refused.
- R11-c: Given E-401 on QB-1003 delivered on 14 December, when checked for damage on day seven, then it qualifies for Rs 6,500.
- R11-d: Given H-301 on QB-1004 delivered on 13 December, when checked for damage on day eight, then it is refused.
- R12-a: Given two F-102 units at Rs 260 on QB-1001, when staff check and issue a damaged-item refund, then both amounts are Rs 520, excluding the fee and other item.
- R13-a: Given F-102 on QB-1001 was refunded, when staff check it again, then it is refused while damaged G-201 still qualifies.
- R14-a: Given two successful checks for the same line, when staff issue both in sequence, then only the first succeeds. The next eligible line receives RF-0002.
- R14-b: Given a fresh store, when staff attempt a late refund for QB-1004 before a valid one for QB-1003, then only the latter is recorded and receives RF-0001.

### Tickets and store histories

- R15-a: Given otherwise valid tickets, when staff submit summaries of 0, 1, 200 and 201 characters, then only 1 and 200 pass. A 201-character summary containing a phone number still fails even if masking shortens it.
- R15-b: Given a valid complaint, when submitted without an order, with QB-1001 or with QB-9999, then only the last is refused.
- R16-a: Given a valid summary, when staff select each of the 24 permitted category and priority pairs, then all succeed. An unknown category or priority is refused.
- R17-a: Given a fresh store, when staff create two valid tickets, then their references are T-0001 and T-0002.
- R18-a: Given two empty stores, when staff add one ticket and one refund to the first, then its histories each contain one record and both histories in the second remain empty.

## 5. Edge cases

A well-formed but unknown reference differs from an invalid reference. A valid reason can still fail for the item's category. A previous eligibility check cannot reserve a refund or override a later refusal.

## 6. Not included

Chat, staff approval screens, model calls, event logging, triage and attack detection belong to later work. This feature simulates refunds and keeps records only for the current store session.

## 7. Questions and client answers

| Question | Client's answer |
|---|---|
| Does the delivery day count as day one? | R11 defines it as day zero. |
| Does a refused refund take a reference number? | R14 reserves numbers for successful refunds. |

## 8. Change log

- v1 (2026-12-17) — Clean rebuild draft covering R1–R18, including the original ticket length boundary.
- 2026-12-17 — User approved all 27 criteria for planning.
