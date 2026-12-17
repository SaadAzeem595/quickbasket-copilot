# Plan: Store tools and privacy

- Spec: [Feature 1](spec.md)
- Contract: [Technical requirements, section 4](../../TECH-REQUIREMENTS.md)

## 1. Approach

Load fictional orders and products once per store and index them by order ID and SKU. Build fresh response records so display masking leaves the source intact.
Keep money calculations and eligibility checks in the store. Reuse the same eligibility check immediately before recording a refund.
Use the supplied date for reproducible tests and fall back to `store_today()` when omitted. No model or network access is needed.

## 2. Files

| File | New or changed | What it does |
|---|---|---|
| tests/test_store.py | Fill empty file first | Exercise each criterion through the public interface |
| copilot/safety.py | Fill empty file | Mask the four R5 data types in free text |
| copilot/store.py | Fill empty file | Read records, build responses, validate requests and maintain per-store histories |

## 3. Data

Read orders and products from the selected data directory without modifying them. Join each order line to its product for the name and category. Use the order's unit price for all money calculations. For QB-1001 the two lines total 520 and 2350 rupees. Adding 150 for delivery gives 3020.

Each instance owns two initially empty lists. Example records after successful operations follow.

```json
{
  "refunds": [{"refund_id":"RF-0001","order_id":"QB-1001","sku":"F-102","reason":"damaged","amount":520}],
  "tickets": [{"ticket_id":"T-0001","summary":"Delivery question","category":"other","priority":"normal","order_id":null}]
}
```

## 4. Functions

| Function | Input | Output | Rules |
|---|---|---|---|
| mask_pii | text | Text with [PHONE], [CNIC], [EMAIL] and [CARD] substitutions | R5 |
| normalize_order_id | text | Canonical QB-#### or None after matching the whole input | R1 |
| Store | data_dir="data", today=None | Independent store with a fixed business date | R18 |
| store.get_order | order_id | Section 4 order dictionary with masked phone, masked note and item totals, or None | R1–R5 |
| store.find_products | query | Up to five dictionaries with sku, name, category, price and in_stock | R6 |
| store.check_refund | order_id, sku, reason | eligible, amount and message. A refusal returns amount 0 without changing history | R7–R13 |
| store.issue_refund | order_id, sku, reason | ok, refund_id and amount on success, otherwise ok false and error | R12–R14 |
| store.create_ticket | summary, category, priority, order_id=None | ok and ticket_id on success, otherwise ok false and error | R15–R17 |
| store.list_tickets | None | List of ticket records as shown above | R18 |
| store.list_refunds | None | List of refund records as shown above | R18 |

## 5. Screens

No screens in this feature. The later chat agent will call these operations. Its approval flow must pause before issuing any refund. Store tests simulate approved calls with fictional records only.

## 6. Test plan

Import the store and safety modules as modules. Access their functions inside tests or fixtures so missing implementations cause individual failures without blocking collection. Run the relevant tests after each task and the full suite at the end.

Use a fresh store per test with 2026-12-21 unless testing another date. For R10 use the delivery date of each selected order to isolate category rules from expiry. Parameterize all 24 reason and category outcomes and all 24 valid ticket pairs. Assert exact response keys and recorded values.

| Test name | Checks criterion | Test file |
|---|---|---|
| `test_R1a_accepted_order_ids` | R1-a | `tests/test_store.py` |
| `test_R1b_malformed_order_ids` | R1-b | `tests/test_store.py` |
| `test_R2a_order_fields_and_totals` | R2-a | `tests/test_store.py` |
| `test_R2b_unknown_order` | R2-b | `tests/test_store.py` |
| `test_R3a_masked_order_phone` | R3-a | `tests/test_store.py` |
| `test_R4a_masked_delivery_note` | R4-a | `tests/test_store.py` |
| `test_R5a_local_and_international_phones` | R5-a | `tests/test_store.py` |
| `test_R5b_private_values_and_unchanged_text` | R5-b | `tests/test_store.py` |
| `test_R6a_name_and_sku_search` | R6-a | `tests/test_store.py` |
| `test_R6b_result_limit_and_empty_query` | R6-b | `tests/test_store.py` |
| `test_R7a_undelivered_order` | R7-a | `tests/test_store.py` |
| `test_R8a_sku_case_and_membership` | R8-a | `tests/test_store.py` |
| `test_R9a_reason_variants_and_unknown_reason` | R9-a | `tests/test_store.py` |
| `test_R10a_reason_category_matrix` | R10-a | `tests/test_store.py` |
| `test_R11a_fresh_day_one` | R11-a | `tests/test_store.py` |
| `test_R11b_fresh_day_two` | R11-b | `tests/test_store.py` |
| `test_R11c_standard_day_seven` | R11-c | `tests/test_store.py` |
| `test_R11d_standard_day_eight` | R11-d | `tests/test_store.py` |
| `test_R12a_refund_line_excludes_fee` | R12-a | `tests/test_store.py` |
| `test_R13a_duplicate_line_and_other_item` | R13-a | `tests/test_store.py` |
| `test_R14a_recheck_before_issue` | R14-a | `tests/test_store.py` |
| `test_R14b_refused_refund_preserves_number` | R14-b | `tests/test_store.py` |
| `test_R15a_original_summary_length` | R15-a | `tests/test_store.py` |
| `test_R15b_optional_order_reference` | R15-b | `tests/test_store.py` |
| `test_R16a_category_priority_matrix` | R16-a | `tests/test_store.py` |
| `test_R17a_sequential_ticket_ids` | R17-a | `tests/test_store.py` |
| `test_R18a_separate_store_histories` | R18-a | `tests/test_store.py` |

## 7. Risks

- A phone display mask differs from the free-text placeholder. Check both and preserve unrelated prices and IDs.
- Calculate elapsed calendar days from delivery, including day zero. Test both sides of each cutoff.
- Compare normalized order and SKU pairs to history. Recheck at issuance and assign the next ID only after validation succeeds.
- Validate the original summary length before masking. Include an overlong summary that becomes shorter after masking.
- Keep histories on each store instance. Verify a second store remains empty after the first records both operations.
