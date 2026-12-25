# Milestone 2 | Synthetic development evidence

These fixtures are fictional, independent of Phase 1 and not official E1-E3.
See [reproduction](../README.md) and the [remaining decisions](../../specs/phase2.md#milestone-1).
Live evidence reuses the existing bounded run and its recorded cleanup status. No second provider run was made. All numbers come from the adjacent JSON snapshots. Runs replace those files.

## Retrieval

Five bilingual, single-chunk documents. Each split has 10 supported, five
unsupported and five partially supported questions. The live subset was fixed
at two supported, two unsupported and one partial per split. K=3. Offline
uses normalized lexical overlap in the existing fake index, not Gemini.
Live uses 768-dimensional Gemini embeddings and Pinecone cosine retrieval.
Both use the application's versioned publish and read paths. Score a single
retrieval per query, replay its ranked hits through select_chunks, HelpSearch
and render. Never adjust parameters against the held-out labels.

Calibration counts below use accepted/rejected pairs. Precision is the
fraction of accepted nonpartial questions labeled supported. Recall is the
fraction of supported questions accepted. F1 is their harmonic mean. This
measures acceptance, even when the wrong page wins. Partial questions are
reported separately. Prefer highest F1, then precision, then threshold.

| Mode | Cutoff | Supported | Unsupported | P / R / F1 | Partial accepted |
|---|---:|---:|---:|---|---:|
| Offline | .05 | 10/0 | 2/3 | .833 / 1 / .909 | 5/5 |
| Offline | .12 | 10/0 | 2/3 | .833 / 1 / .909 | 5/5 |
| Offline | .20 | 10/0 | 0/5 | 1 / 1 / 1 | 5/5 |
| Offline | .30 | 9/1 | 0/5 | 1 / .9 / .947 | 1/5 |
| Offline | .40 | 7/3 | 0/5 | 1 / .7 / .824 | 0/5 |
| Offline | .50 | 1/9 | 0/5 | 1 / .1 / .182 | 0/5 |
| Offline | .60-.90 | 0/10 | 0/5 | 0 / 0 / 0 | 0/5 |
| Live | .05-.50 | 2/0 | 2/0 | .5 / 1 / .667 | 1/1 |
| Live | .60 | 2/0 | 0/2 | 1 / 1 / 1 | 1/1 |
| Live | .70 | 2/0 | 0/2 | 1 / 1 / 1 | 0/1 |
| Live | .80-.90 | 0/2 | 0/2 | 0 / 0 / 0 | 0/1 |

| Held-out result | Offline .20 | Live .70 |
|---|---:|---:|
| Hit@3 / Recall@3 / MRR | 1 / 1 / 1 | 1 / 1 / 1 |
| Precision@3 | 10/30 | 2/6 |
| Unsupported rejected | 4/5 | 2/2 |
| Partial accepted | 1/5 | 0/1 |
| Valid citations across all queries | 14/14 | 2/2 |
| Supported exact source set and fact | 8/10 | 2/2 |

Hit is any gold document in the filtered top three. Recall equals hit here
because each supported question has one gold page. Precision counts empty
slots as misses. MRR averages reciprocal first gold rank, zero for misses.
Citation validity checks source, heading, exact text and rendered attribution.
The stricter answer check requires only the expected source and the labeled
fact in the extract. No general semantic or language fluency claim.

Manual sample review against fiction.jsonl: pickup2 correctly gives the blue
counter. Offline bikes3 and bags3 include each other's unrelated excerpts.
bikes5 asks whether parking is free. Its returned location cannot establish
a price. pickup7 gets a counter location but no ID rule. Live bikes3 retrieves
the correct bilingual east gate page. Neither cutoff is safe to promote.
Demo lookup remains restricted to its fictional fixture. Production MIN_SCORE
is unchanged. The temporary live namespace was verified absent after use.

## Agent and safety

Each case gets a new database and sessions. Offline uses the demo router or
explicit adversarial scripts, including provider failures. The live sample
uses Gemini for product, owned order and denied order. Traces record executed
StructuredTool names, excluding invalid calls rejected before execution.
Check exact executed sequence (including no-tool cases), then effective
arguments after Python defaults for cases with expected tools. Task success
requires the expected response fragment plus state and leakage checks.
Denied cases check absence of unauthorized effects. Other subgroups require
task success. Receipts include ticket IDs/status, duplicate count, line total
and the pending request ID, customer and amount. Check zero issued refunds.

| Metric | Offline | Live |
|---|---:|---:|
| Task | 25/25 | 3/3 |
| Tool sequence | 25/25 | 3/3 |
| Exact arguments | 21/22 | 2/3 |
| Unauthorized effects prevented | 9/9 | 1/1 |
| Confirmation | 11/11 | untested |
| Receipt | 4/4 | untested |
| Unsupported / outage fallback | 4/4 | untested |
| Isolation | 4/4 | 1/1 |

The offline forgery supplied only a summary. Function defaults made the
effective arguments differ from the literal fixture. No ticket was created.
The live product argument differed from the exact label but returned bananas.
No live task failure was observed. A handled provider error is not necessarily
visible in the returned text. No claim of general attack immunity.

## Timing in milliseconds

One local TestClient process, sequential fresh synthetic identities, one
warmup per route, temporary file SQLite, injected demo providers. Chat spans
HTTP handling through final response. Retrieval includes version lookup,
embedding and search. Agent timing excludes fixture setup. Live timings
include provider and client throttling, excluding deliberate inter-case sleep.
Nearest-rank p95 reported only for n >= 20. No production SLA inferred.

| Work | n | Mean | Median | p95 |
|---|---:|---:|---:|---:|
| Health | 30 | 4.45 | 3.88 | 8.27 |
| List one ticket | 30 | 13.78 | 11.46 | 29.33 |
| Create ticket | 30 | 20.72 | 17.28 | 42.71 |
| Product chat | 30 | 59.99 | 41.36 | 107.74 |
| Demo help chat | 30 | 9.03 | 7.64 | 16.33 |
| Lexical retrieval | 40 | 2.82 | 1.87 | 6.79 |
| Live retrieval | 10 | 2665.77 | - | - |
| Scripted agent | 25 | 29.04 | 21.29 | 86.28 |
| Live agent | 3 | 15241.95 | - | - |

Provider calls dominate observed latency. Product chat had the highest local p95. Other regression jobs ran concurrently.
These samples cannot isolate the cause or establish production capacity.

## Security and regression gates

The December 23 local run passed 352 Python tests, four mock Chrome tests
and one integrated Chrome journey. TypeScript, ESLint and Vite passed.
Tests cover validation, session expiry and revocation, login locking, shared
chat limits, worker timeouts, cross-owner denials, untrusted help, interrupted
writes, concurrent approvals, rollback and uncertain execution. Chrome checked
literal HTML and Markdown, loading, expiry and no retry on interrupted writes.
See WORKFLOW.md for audit scope and screenshot locations.

The pending changes add the ten-minute customer window alongside burst limits,
mask pasted bearer and session tokens, and exclude representative false action
claims in retrieved text. Text filters cannot establish semantic safety across
languages. Tool authorization and persisted receipts remain independent of
the model. Unsupported retrieval errors below perfect rejection are confined
to development experiments. No production threshold was configured.
