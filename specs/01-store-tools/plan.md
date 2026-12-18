# Plan: Store tools and privacy

- Spec: [Feature 1, revision 2](spec.md)
- Contract: [Technical requirements, Section 4](../../TECH-REQUIREMENTS.md)
- Execution: [Ordered tasks](tasks.md)

## 1. Approach

Review the existing implementation against the 35 criteria in revision 2. Retain working behavior.
Complete and run the contract tests before making any application changes.
Use plain Python for masking, lookup, ticket validation and all financial decisions.
Use only the supplied fictional records and an explicit store date for repeatable checks.

## 2. Files

| File | New or changed | What it does |
|---|---|---|
| `tests/test_store.py` | Extend first | Retain 27 test names, strengthen incomplete assertions and add the eight tests marked Add below. |
| `copilot/safety.py` | Existing, change only for demonstrated gaps | Mask free text. Keep later input guardrails outside this feature. |
| `copilot/store.py` | Existing, change only for demonstrated gaps | Own order normalization, per-instance data, lookups, money calculations, eligibility, issuance, tickets and histories. |
| `copilot/config.py` | Read only | Supply the date through `store_today()` when no date is passed. |
| `data/orders.json`, `data/products.json`, `data/policies.md` | Read only | Supply transaction facts, catalogue details and policy context. Never write to these files. |

## 3. Data

**Loading and isolation.** Read orders and products from `data_dir`. Index them by canonical order ID and SKU within each store. Resolve the business date once per instance. Each store owns two initially empty histories. Return copies of records so masking or editing a response cannot mutate stored facts. Keep identifiers independent across stores and between tickets and refunds.

**Order and catalogue flow.** Match the entire reference against R1, normalize it and look it up. Enrich each order line with the product name and category from the matching SKU. Use the recorded unit price for line totals. For QB-1001, two F-102 units at Rs 260 plus G-201 at Rs 2,350 and delivery at Rs 150 give Rs 3,020. For catalogue searches, compare a nonempty case-insensitive fragment with names and SKUs, retain stock status and return at most five matches.

**Privacy.** Format the order phone separately as four leading digits, a dash, five stars and two trailing digits. For notes and other free text, match complete local and international Pakistani mobile numbers, hyphenated CNICs, emails and 16-digit cards with optional group separators. Replace only matched spans with the R5 labels. Preserve unrelated punctuation, spacing, prices, SKUs and order IDs. Validate ticket summary length before any masking.

**Refund validation.** Use the same deterministic check for enquiries and issuance.

1. Resolve the order and require delivered status. Find the requested line by case-insensitive SKU.
2. Normalize the reason for case, spaces and dashes. Reject unknown reasons and apply the six-by-four matrix in [R9 to R10](spec.md#3-rules).
3. Count calendar days since delivery, starting at zero. Include day one for fresh items and day seven for other categories.
4. Check the canonical order ID and SKU against this store's refund history. For an eligible line return quantity times recorded unit price in integer rupees. Exclude delivery and all other lines.
5. Keep checks read-only. Repeat the full check immediately before issuance. On success assign the next refund ID and append one record. A prior positive check reserves nothing.

**Tickets and refusals.** Validate the original 1 to 200 character summary, category, priority and any supplied order reference before assigning a ticket ID. On any refusal preserve both histories, their existing contents, both next identifiers and the supplied data. Derive each next ID from successful records in its own history.

Example histories after R18-b, shown together for comparison. Each public listing returns its own list.

```json
{
  "tickets": [{"ticket_id":"T-0001","summary":"Review order","category":"complaint","priority":"normal","order_id":"QB-1001"}],
  "refunds": [{"refund_id":"RF-0001","order_id":"QB-1001","sku":"F-102","reason":"damaged","amount":520}]
}
```

## 4. Functions

The signatures below preserve Section 4. Numbered IDs illustrate the first successful operation in each sequence.

| Function | Input | Output | Rules |
|---|---|---|---|
| `mask_pii(text)` | Free text | String with `[PHONE]`, `[CNIC]`, `[EMAIL]` and `[CARD]` substitutions | R4 to R5 |
| `normalize_order_id(text)` | Reference text | Canonical string such as `QB-1001` or `None` | R1 |
| `Store(data_dir="data", today=None)` | Data folder and optional ISO date string | Independent store using `store_today()` when the date is omitted | R11, R18 |
| `store.get_order(order_id)` | Any accepted order reference | Dictionary with `order_id`, `customer_name`, `phone`, `area`, `note`, `status`, `placed_on`, `delivered_on`, `items`, `delivery_fee`, `total`, or `None`. Each item has `sku`, `name`, `category`, `qty`, `price`, `line_total`. | R1 to R5 |
| `store.find_products(query)` | Search text | List of zero to five dictionaries with `sku`, `name`, `category`, `price`, `in_stock` | R6 |
| `store.check_refund(order_id, sku, reason)` | Three strings | `{"eligible": bool, "amount": int, "message": str}` with amount 0 on refusal | R7 to R13 |
| `store.issue_refund(order_id, sku, reason)` | Three strings | `{"ok": True, "refund_id": "RF-0001", "amount": int}` or `{"ok": False, "error": str}` | R7 to R14 |
| `store.create_ticket(summary, category, priority, order_id=None)` | Three strings and an optional order reference | `{"ok": True, "ticket_id": "T-0001"}` or `{"ok": False, "error": str}` | R15 to R17 |
| `store.list_tickets()` | None | List of dictionaries with `ticket_id`, `summary`, `category`, `priority`, `order_id` | R15 to R18 |
| `store.list_refunds()` | None | List of dictionaries with `refund_id`, `order_id`, `sku`, `reason`, `amount` | R13 to R14, R18 |

## 5. Screens

No user interface or model is involved. Simulate approved issuance through the store interface. Staff review screens, chat and logging belong to later features.

## 6. Test plan

Use a fresh store dated `2026-12-21` per independent example. Keep the same store for multi-step checks and use two for R18-a. Run offline without credentials. Assert exact keys, types and values, including zero amounts on ineligible checks. Compare both histories before and after refusals and confirm subsequent successful IDs.

Exercise all 24 refund combinations with QB-1001 F-102 and G-201, QB-1024 H-301 and QB-1003 E-401. For R11 use QB-1014, QB-1001, QB-1002, QB-1013, QB-1003 and QB-1004 for days 0, 1, 2, 6, 7 and 8 respectively. Cover all 24 valid ticket pairs and invalid alternatives. Use multiple examples inside a criterion's named test.

Each row maps one criterion to one test. Review and Add describe the original plan. All 35 named tests now exist and pass across 80 cases.

| Rule | Checks criterion | Public operation | Test name | Test file | Action |
|---|---|---|---|---|---|
| R1 | R1-a | `normalize_order_id` | `test_R1a_accepted_order_ids` | `tests/test_store.py` | Review |
| R1 | R1-b | `normalize_order_id` | `test_R1b_malformed_order_ids` | `tests/test_store.py` | Review |
| R2 | R2-a | `store.get_order` | `test_R2a_order_fields_and_totals` | `tests/test_store.py` | Review |
| R2 | R2-b | `store.get_order` | `test_R2b_unknown_order` | `tests/test_store.py` | Review |
| R3 | R3-a | `store.get_order` | `test_R3a_masked_order_phone` | `tests/test_store.py` | Review |
| R4 | R4-a | `store.get_order`, `mask_pii` | `test_R4a_masked_delivery_note` | `tests/test_store.py` | Review |
| R5 | R5-a | `mask_pii` | `test_R5a_local_and_international_phones` | `tests/test_store.py` | Review |
| R5 | R5-b | `mask_pii` | `test_R5b_private_values_and_unchanged_text` | `tests/test_store.py` | Review |
| R5 | R5-c | `mask_pii` | `test_R5c_ordinary_text_preserved` | `tests/test_store.py` | Add |
| R6 | R6-a | `store.find_products` | `test_R6a_name_and_sku_search` | `tests/test_store.py` | Review |
| R6 | R6-b | `store.find_products` | `test_R6b_result_limit_and_empty_query` | `tests/test_store.py` | Review |
| R6 | R6-c | `store.find_products` | `test_R6c_partial_sku_and_out_of_stock` | `tests/test_store.py` | Add |
| R7 | R7-a | `store.check_refund` | `test_R7a_undelivered_order` | `tests/test_store.py` | Review |
| R7 | R7-b | `store.check_refund` | `test_R7b_placed_cancelled_and_packed` | `tests/test_store.py` | Add |
| R8 | R8-a | `store.check_refund` | `test_R8a_sku_case_and_membership` | `tests/test_store.py` | Review |
| R9 | R9-a | `store.check_refund` | `test_R9a_reason_variants_and_unknown_reason` | `tests/test_store.py` | Review |
| R10 | R10-a | `store.check_refund` | `test_R10a_reason_category_matrix` | `tests/test_store.py` | Review |
| R11 | R11-a | `store.check_refund` | `test_R11a_fresh_day_one` | `tests/test_store.py` | Review |
| R11 | R11-b | `store.check_refund` | `test_R11b_fresh_day_two` | `tests/test_store.py` | Review |
| R11 | R11-c | `store.check_refund` | `test_R11c_standard_day_seven` | `tests/test_store.py` | Review |
| R11 | R11-d | `store.check_refund` | `test_R11d_standard_day_eight` | `tests/test_store.py` | Review |
| R11 | R11-e | `store.check_refund` | `test_R11e_fresh_day_zero` | `tests/test_store.py` | Add |
| R11 | R11-f | `store.check_refund` | `test_R11f_standard_day_six` | `tests/test_store.py` | Add |
| R12 | R12-a | `store.check_refund`, `store.issue_refund` | `test_R12a_refund_line_excludes_fee` | `tests/test_store.py` | Review |
| R13 | R13-a | `store.check_refund`, `store.issue_refund` | `test_R13a_duplicate_line_and_other_item` | `tests/test_store.py` | Review |
| R14 | R14-a | `store.issue_refund`, `store.list_refunds` | `test_R14a_recheck_before_issue` | `tests/test_store.py` | Review |
| R14 | R14-b | `store.issue_refund`, `store.list_refunds` | `test_R14b_refused_refund_preserves_number` | `tests/test_store.py` | Review |
| R14 | R14-c | `store.issue_refund`, `store.list_refunds` | `test_R14c_direct_issue_refusals` | `tests/test_store.py` | Add |
| R15 | R15-a | `store.create_ticket` | `test_R15a_original_summary_length` | `tests/test_store.py` | Review |
| R15 | R15-b | `store.create_ticket` | `test_R15b_optional_order_reference` | `tests/test_store.py` | Review |
| R16 | R16-a | `store.create_ticket` | `test_R16a_category_priority_matrix` | `tests/test_store.py` | Review |
| R17 | R17-a | `store.create_ticket`, `store.list_tickets` | `test_R17a_sequential_ticket_ids` | `tests/test_store.py` | Review |
| R17 | R17-b | `store.create_ticket`, `store.list_tickets` | `test_R17b_ticket_refusal_preserves_number` | `tests/test_store.py` | Add |
| R18 | R18-a | `Store`, `store.list_tickets`, `store.list_refunds` | `test_R18a_separate_store_histories` | `tests/test_store.py` | Review |
| R18 | R18-b | `Store`, `store.list_tickets`, `store.list_refunds` | `test_R18b_exact_history_records` | `tests/test_store.py` | Add |

## 7. Risks

- A missing dependency can prevent collection. Record the import failure separately from an unmet criterion.
- A prior eligibility result can become stale. Check twice before issuing twice and inspect both histories.
- Masking can shorten invalid summaries. Check the original length with the 201-character example.
- Product prices and delivery fees can distort refunds. Compare the approved amount with the original order line.
- Shared lists can leak state. Compare two stores after only one receives a ticket and a refund.
