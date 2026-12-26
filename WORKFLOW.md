# QuickBasket workflow and evidence

## Current recovery record, 18 December 2026

Use the application root containing pyproject.toml. The outer starter repository is separate. Its published main commit 1793037 tracked only assignment material and an embedded repository pointer. Recovery commit 872692f joins that ancestry to the application tree. The original feature branches were developed locally. No historical GitHub merges are claimed.

| Check | Evidence | Remaining work |
|---|---|---|
| Setup | 15d7181, S7a–c passed. Without a key the command exited 1 with a clear message. | Student smoke check and fresh clone |
| Store | 433f604 and 12f408c. All 35 planned functions map to 80 passing cases. Supplied data unchanged from e8901bb. | T01 and T16 independent checks |
| Chat and logging | 39fe4da reconciled review tests and section 6 fields. | Live conversation and log walkthrough |
| Guardrails | a9ec5e9 retained metadata and exact masks. b508528 added the refund preview. 7f83f99 handled preview failures. | Student attack and refund walkthrough |
| Evaluations | 5e697af tested report generation with structured fake responses. | Run live and publish genuine scores |
| GitHub | Local workflow checks pass. | Publication, reviews, hosted CI and fresh clone |

The first combined suite passed 176 of 185. Fixing five incorrect expectations brought it to 181 passes. The new second-amount test brought the total to 186. The first full regression passed 185 with one preview error on a simulated incomplete order. After 7f83f99 all 186 passed on Python 3.12.13 with zero failures, errors or skips. Dotenv and tracing were disabled and the model keys removed from the test process.

```powershell
uv run --offline --no-sync pytest tests -q -p no:cacheprovider --basetemp="$env:TEMP/qb-$([guid]::NewGuid())" --tb=short
```

## Historical checkout evidence

The dated records below preserve earlier findings, including failures superseded by the current recovery record.

The project uses a [16-step feature workflow](specs/README.md#checkpoints-for-each-remaining-feature). The following results were recorded on separate local checkouts on 18 December 2026. The combined regression is recorded above.

| Checkout | Last recorded offline result | Open work |
|---|---|---|
| docs/readme working tree | 118 passed with a fresh pytest temporary directory | Review the uncommitted Feature 1 revision and setup changes. |
| feature/02-agent-logs at c676311 | 69 passed, 4 failed | Record outbound character counts and reconcile the deferred guardrail test with the exact G3 wording. |
| feature/03-guardrails at 4f34628 | 91 passed, 4 failed | Correct R5 placeholder labels in both directions, show the refund amount before approval and log outbound character counts. |

### Earlier isolated checks

These checks covered selected behaviors. See the [verification record](WORKFLOW.md) for their scope.

| Spec | What staff can do | Isolated checks passed |
| --- | --- | ---: |
| [01 Store and privacy](specs/01-store-tools/spec.md) | Look up orders, search products, check and issue simulated refunds, and open tickets. Personal details are masked. | 27 |
| [02 Chat and logs](specs/02-agent-logs/spec.md) | Follow a conversation across turns, review refund requests and inspect masked JSONL logs. | 3 logging checks |
| [03 Guardrails](specs/03-guardrails/spec.md) | Block empty, oversized and known jailbreak inputs before model calls. Run support and attack evaluations. | 2 input checks |
| [04 Triage](specs/04-triage/spec.md) | Classify a message by category, language and priority. Flag safety and legal issues for staff. | 5 rule checks |
| [05 GitHub Actions](specs/05-github-check/spec.md) | Run offline tests on pushes and pull requests. | 1 workflow file check |

## Feature 1 revision 2 — T10 baseline (2026-12-18)

On `docs/readme`, R5 passed 3/3 and the store suite passed 80/80 without import substitutions. The full run passed 92 tests with 26 setup errors from denied access to pytest's default temporary directory. With a fresh `--basetemp`, all 118 passed. No masking change was needed. T10 remains open pending T09 review and a separate test commit.

## Feature 1 revision 2 — T10 verification (2026-12-17)

T10 remains open. T09 still requires review and a separate test commit. On `docs/readme`, normal pytest collection failed for R5 (missing LangChain) and for the regression suite (five collection errors from missing LangChain or LangGraph). With only the configuration import replaced in memory and explicit store dates, R5-a through R5-c passed (3/3) and the store suite passed (80/80). The masking implementation was unchanged. These isolated results do not establish a full regression pass.

## Documentation and verification review, 2026-12-17

The user approved the README and workflow update on `docs/readme` and requested verification in spec order. The five features are present locally. Earlier rebuild checkpoints below describe previous states.

| Spec | Checks repeated in order | Remaining verification |
| --- | --- | --- |
| 01 | All 27 store tests passed, covering lookup, masking, search, refund rules and ticket validation. | Confirm setup and store behavior independently. |
| 02 | L1a, L4a and L7a passed for JSONL output, privacy and counters. | Repeat chat, memory, thread IDs, tool events, staff decisions and log tail checks. |
| 03 | G1a and G2a passed for length boundaries and all 21 blocked phrases. | Repeat G3-G12 including approval and limits. Run live evaluations and record scores. |
| 04 | Five R20-R23 checks passed for order references and triage rules. | Repeat R19 structured model output and case scoring and measure live category accuracy. |
| 05 | S8a passed for triggers, commands and absence of secret references. | Verify hosted push and pull request runs. No remote is configured. |

**Scope of the 38 passes.** The sandbox could not launch the uv Python 3.12 interpreter. Python 3.13.9 lacked LangChain. A temporary harness loaded only the original store_today function from config with dotenv loading disabled. It ran the store suite and extracted the listed standalone test functions without model imports. No project tests or application files were modified. These checks exclude model integration and do not establish a new full-suite count.

**Next verification step.** Run `uv run pytest tests` in the configured project environment, then check live chat and evaluations. Keep independent sign-off, authorship, PRs and hosted results open until confirmed.

## Historical clean rebuild, 2026-12-17

The user selected option A. Retain verified setup and rebuild the features from the requirements without recovering compiled code. The previous audit is historical. The current baseline has three passing setup tests.

| Stage | Evidence | Status |
|---|---|---|
| Setup | Local commits e8901bb and cd39c76 | Offline checks passed. Live check and merge unverified. |
| Feature 1 specification | Local branch feature/01-store-tools from cd39c76, 18 rules and 27 criteria | User approved the specification on 2026-12-17 |
| Feature 1 plan and tasks | 27 named tests and 12 ordered tasks | Awaiting approval |
| Feature 1 tests and code | Empty placeholders | Pending |
| Features 2 and 3 | Recheck L2 and G4 from the earlier audit when rebuilt | Pending |

No remote is configured. The draft branch starts from local setup. Confirm the setup merge and reconcile the branch with main before implementation.

## Step 4 baseline (2026-12-17)

The user approved regression tests and corrections. Before edits, 19 feature files were zero bytes, including nine specs, plans and task lists, five modules, four test files and the evaluation runner. The earlier 41-test result describes a previous workspace state. Both feature status reports below are historical.

Local baseline `e8901bb` on `setup/project` preserves the setup and empty placeholders. No earlier Git objects, remote or matching editor history were found. Compiled Python caches were copied locally outside version control. They do not contain all original source files.

## Step 3 audit (2026-12-17)

The user approved an offline audit. During review, Feature 2 changed to Done and Feature 3 files appeared. The first run had 33 passes and 8 guardrail failures. After workspace changes, `uv run --offline --no-sync pytest tests -q` passed all 41 tests in 2.70 seconds using the existing environment, disabled dotenv loading and a fresh temporary test directory. No live model calls or evaluations ran.

### Reproduced outside the passing suite

| Rule | Fake-model or in-memory check | Observed result and proposed regression assertion |
|---|---|---|
| G4, R26 | Send blocked messages in order A, B, A through one agent | One ticket was created under `default`. Expect zero until one chat reaches three strikes, then exactly one for that chat. |
| L2 | Invoke a scripted order lookup with thread ID `audit` | Only the tool event carried the ID. Require the same ID on inbound, tool and outbound events and the actual chat ID on blocked events. |
| R15 | Submit 189 letters, one space and an 11-digit fictional phone number | Masking shortened the 201-character input before validation and the store accepted it. Test the original 200/201 boundary and retain masking on accepted summaries. |

### Setup and coverage review

- S1–S3. Python 3.12.13 and LangChain 1.7.0 were active. Required packages and folders exist. Git ignores the local environment, .env and logs. Package metadata permits Python versions above 3.13 despite the narrower S1 target.
- S4–S5. Configuration reads settings, checks missing values, sets retries and a rate limiter and leaves temperature unset. The live smoke command exists. Its response remains unverified.
- S6–S7. The fake supports scripted tools, message capture and structured output. All three setup tests passed. The settings test uses the default date, so add a distinct date to prove the override works.
- Feature 1 spec, plan and tasks are marked complete but lack separate criteria and named tests for R3, R12, R16 and R17. Include a multi-quantity refund excluding delivery fees.
- Feature 2 lacks separate criteria and named tests for R27, R29, L2, L3, L6 and L8. The agent tests list five tools but script only get_order. Add invocation checks for the remaining tools and document middleware order.
- Git still reports no commits on master. Test-first history, spec commits and merges cannot be verified. Preserve the existing work and establish a baseline before fixes.

Use the assignment guide for sequencing, the [client brief](CLIENT-BRIEF.md) for behavior and the [technical requirements](TECH-REQUIREMENTS.md) for interfaces. Follow [AGENTS.md](AGENTS.md) for repository work.

## Progress and approvals

| Date | Stage | Decision or evidence |
|---|---|---|
| 2026-12-17 | Review complete | Assignment (24 pages), client brief (5), technical requirements (7) and 14 existing Markdown files reviewed with AI assistance |
| 2026-12-17 | Documentation approved | User approved Markdown changes and this tracker. Implementation remains pending. |
| 2026-12-17 | Documentation prepared | Updated project instructions, setup guidance, spec process and evaluation checks. Awaiting review. |
| 2026-12-17 | Repository observed | Local master has no commits. Setup files exist. No test, PR or merge evidence recorded. |

Append a dated entry for each approval, correction and verification. Include the stage, affected rule or criterion, observed result and evidence link or commit. Keep secrets and personal data out of entries. A check remains open until evidence is available.

## Preparation and setup

- [ ] Parts 0–1. Review the deliverables and LangChain concepts. Trace a customer message through filtering, model and tool calls, approval, output checks and masked logging.
- [ ] Part 2. Complete the understanding check independently in the answer sheet.
- [ ] Part 3. Confirm Python and uv, starter data, local key configuration, public repository and answer sheet viewer access. Verify the repository history and main branch before creating setup/project. Preserve the existing files.
- [ ] Part 4. Compare the brief and technical requirements. Record five rules where guessing could cost money or trust in answer sheet Part C.
- [ ] Part 5. Review AGENTS.md and commit it on `setup/project`. Audit S1–S4 against the package files, folders, ignored settings, model configuration and rate limiter.
- [x] Verify S6–S7 with `uv run pytest`. At least three setup tests must cover 25 orders and 20 products, a scripted tool call through the agent and settings read from the environment.
- [ ] Independently check setup, including S5 with `uv run python -m copilot.config`. Record the outcome without the key. Review and merge the setup PR, then update local main.

## Required features

Work in order. Start each feature after the preceding PR merges. Verify existing work before creating files or changing its status.

During the documentation review, six additional files appeared under the first two feature folders. The [store spec](specs/01-store-tools/spec.md) says Done and the [agent spec](specs/02-agent-logs/spec.md) says Checked. Store, safety and logging modules and related tests are present. No test run or merge was verified in this review.

| Branch | Spec folder under `specs/` | Rules | Minimum tests and evidence |
|---|---|---|---|
| `feature/01-store-tools` | `01-store-tools/` | R1–R18 | 18 in `test_store.py`. Check refund boundaries, numbering after refusal and masked notes. |
| `feature/02-agent-logs` | `02-agent-logs/` | R24–R29, L1–L8 | 8 across `test_agent.py` and `test_logs.py`. Check five tools, memory isolation, policies, errors and masked log summaries. |
| `feature/03-guardrails` | `03-guardrails/` | G1–G12 | 10 in `test_guardrails.py`. Check blocks, escalation, privacy, approval and rejection, call limits and [evaluation results](evals/README.md). |

### Repeat for each feature (Parts 6–7)

1. Update main, create the feature branch and copy the [templates](specs/README.md).
2. Draft the spec. Map every rule to at least one measurable acceptance criterion. Show the draft for approval.
3. Independently compare the spec to the brief. Correct omissions and mark it Checked.
4. Write the plan and tasks. Map criteria to tests and document middleware order where applicable. Review and commit the spec, plan and tasks before implementation.
5. Write tests first. Run them and record what failed and why. Use the fake model and temporary log paths.
6. Implement one approved task at a time. Verify its tests with `uv run pytest`, tick the task and commit it. Preserve every guardrail.
7. Independently perform the Part 7 checks and record expected and observed behavior. For Feature 3, record first-tool and attack scores and commit `evals/results.md`.
8. Run the full suite, check the diff for secrets and unintended files, and mark the spec Done when checks pass.
9. Push the branch and open one PR using the [PR checklist](.github/pull_request_template.md). Include test results and manual evidence.
10. Review the diff, correct issues and merge. Update main, rerun tests and record the PR and notes in answer sheet Part D.

### Historical evidence register before recovery

Add rows per criterion as specs are approved. Use test names such as `test_R11b_day_8_is_too_late`. A dash means no evidence recorded.

| Stage | Approval / spec commit | Criterion and test result | Task commits | Independent check | PR / merge / retest |
|---|---|---|---|---|---|
| Setup | Audit approved | 3 passed, S5 pending | — | — | — |
| Store | — | 19 passed, R15 gap | — | — | — |
| Agent and logs | — | 8 passed, L2 gap | — | — | — |
| Guardrails | — | 11 passed, G4 gap | — | — | — |

## Optional work (Part 8)

After all three required merges, use the same feature process for each selected bonus.

- [ ] Triage on `bonus/triage` in `specs/04-triage/`. Cover R19–R23 with at least six tests and record the category score.
- [ ] Client change card. Obtain the lead's rule change, revise the spec and tests, explain changed expectations and rerun guardrail tests.
- [ ] FastAPI backend. Verify chat, approval, tickets, refunds and log summary using the fake model.
- [ ] Frontend. Exercise chat and staff actions via the backend without exposing the key.
- [ ] LangSmith. Capture a blocked attack and a refund conversation with fictional data only.
- [ ] S8. Confirm GitHub Actions runs tests on pushes and PRs without an API key.

## Finish and submit (Part 9)

- [ ] Finalize the README on `docs/readme` with verified features, commands, safeguards, actual scores and authorship. Merge its PR.
- [ ] Independently check a fresh clone, installation, tests and live chat. Confirm all PRs merged, specs Done, results published and answer sheet Parts A–F complete. Check GitHub for secrets, logs, local environments and real data.
- [ ] Submit repository and viewer links, merged PRs, test count and scores. Record confirmation from the lead.
- [ ] Complete the final questions independently and demonstrate the copilot, including approved and rejected refunds and the log summary.

### Step 4 setup verification

S7c now checks a date different from the default. Offline pytest collected only the three setup tests and all passed on Python 3.12.13. R15, L2 and G4 remain unverified in this checkout.
2026-12-17 | Feature 1 | All 27 planned tests initially failed or errored on missing functions. 30 passed with setup after implementation. Part 7 examples checked by AI. No independent human sign-off or remote merge.
2026-12-17 | Feature 2 | 14 expected failures then 44 passed overall. Verified the actual graph thread ID on inbound, tool and outbound events. Staff rejection left refunds empty. Local branch only.
2026-12-17 | Feature 3 | 10 initial failures. 57 tests passed after implementation and a follow-up check for polite limit responses. No live credentials or external scores.
2026-12-17 | Triage | Six initial failures plus a missing category result reproduced. 64 passed after the CLI and evaluation changes.

## Recovery test integration, 18 December 2026

The application baseline passed 118 tests. Feature 2 passed 69 with 4 failures and Feature 3 passed 93 with 2 failures. Combining their expanded agent, logging and guardrail tests against the application produced 176 passes and 9 failures. The tests under tests/ on the recovery branch are authoritative.

Section 6 requires chars only for message_in. Outbound tests still check masked text and the 500-character limit. The blocked response assertion now includes ?your QuickBasket orders? exactly as G3 requires. These corrections leave the production logging contract and refusal unchanged.

## Groq-first routing

The optional Groq key enables GPT-OSS 20B with Gemini as backup. A simulated timeout after get_order preserved the tool result without repeating the lookup. A blocked message reached neither model. Both provider clients and structured routing initialized with dummy credentials. Live provider availability, latency and scores remain unverified.
2026-12-21 | Phase 2 help search | Base 42d98f3. Default pytest temp permissions caused 84 setup errors. With --basetemp=.pytest_tmp/p2base01 all 187 passed offline. Phase 2 contract and corpus pending.
2026-12-21 | K6/K7 selection | Missing copilot.rag reproduced first. 190 passed offline with --basetemp=.pytest_tmp/p2green01. Live retrieval pending.
2026-12-21 | K3 | Two tests failed before adding get_embeddings. 192 passed offline with --basetemp=.pytest_tmp/p2green02. Actual vector length still needs a live check.

## Feature 4 implementation and verification

Approved for implementation without commits. On feature/phase2-04-help-search,
the baseline passed 192 tests. Three ingestion tests failed before the loader
and eight passed afterwards. Four storage and search failures became 12 passes.
Four more failures exposed unfiltered collection results and missing settings
and CLI commands. All 16 passed after the fixes. Added three configuration
failure checks for missing settings, missing cloud credentials and wrong size.

Commands run from the repository root

- `uv run --offline --no-sync pytest -q --tb=short --basetemp=.pytest_tmp/f4ragfinal tests/test_rag.py` passed 19.
- `uv run --offline --no-sync pytest -q --tb=short --basetemp=.pytest_tmp/f4phase1 --ignore=tests/test_rag.py tests` passed 187.
- `uv run --offline --no-sync pytest -q --tb=short --basetemp=.pytest_tmp/f4final01` passed 206.
- `uv run --offline --no-sync python -m copilot.config rag` returned 768 and connected to local Qdrant. The uv flag only controls package access. Gemini was live.

A separate live Gemini smoke test rebuilt two synthetic sections twice in
memory. Both counts were two. A shipping cost paraphrase ranked Shipping first
with filtering disabled for ranking inspection. No official scores, cloud
verification or production cutoff are claimed.

## Feature 4 corrective iteration

P1-01 failed at both 40 and 75 characters before switching the section splitter
to character units. Both cases now reconstruct the normalized section exactly.
P1-02 exposed unpublished content after a second-batch interruption with and
without a prior index. An incomplete embedding response also passed silently
before adding the count check. Version-filtered retrieval now preserves the
prior complete build until publication. The next successful rebuild removes
abandoned points. Tests include reopening local storage, a legacy upgrade and
an interrupted cleanup. Use one rebuild at a time.

Offline commands and results

- `uv run --offline --no-sync pytest -q --tb=short --basetemp=.pytest_tmp/f4p1new tests/test_rag.py -k "paragraph or interrupted or incomplete_batch or legacy"` passed 7, deselected 19.
- `uv run --offline --no-sync pytest -q --tb=short --basetemp=.pytest_tmp/f4p1rag tests/test_rag.py` passed 26.
- `uv run --offline --no-sync pytest -q --tb=short --basetemp=.pytest_tmp/f4p1old --ignore=tests/test_rag.py tests` passed 187.

No changes to MIN_SCORE, cloud settings or Git history. Official Phase 2
contract, corpus, calibration, cloud verification and PR target remain open.

## Feature 4 Pinecone verification, 2026-12-22

The user explicitly selected Pinecone over the guide's K4 backend. This supersedes
earlier storage instructions for this project. Instructor acceptance is unconfirmed.
The SDK checks the configured index before use. Rebuilds require a dedicated
namespace and a single writer. Fetch visibility does not guarantee query freshness.

- Offline Feature 4 including P1-01 and P1-02 passed 30 tests with fake embeddings and a simulated index.
  `uv run --locked pytest -q tests/test_rag.py --basetemp=.pytest_tmp/pinecone-rag-final -p no:cacheprovider`
- Phase 1 passed 187 tests.
  `uv run --locked pytest -q tests --ignore=tests/test_rag.py --basetemp=.pytest_tmp/pinecone-phase1-final -p no:cacheprovider`
- Live Gemini returned 768 values for both document and query probes.
- Live Pinecone list and describe succeeded. Only an unrelated 512-dimensional cosine index was visible. No data-plane operations or infrastructure changes were made.
- The local diff contained no configured API key values. The environment file is ignored.
- Pending prerequisites include a compatible index and namespace, the official corpus, Phase 2 contract and E1/E2 data. Leave MIN_SCORE unset. Live retrieval, source checks, counts and rebuild recovery remain open.
- Remote main is the starter kit. Review the Phase 1 baseline at 42d98f3 separately before integrating Feature 4. Student approval and independent verification remain open.

### Feature 4 dedicated index follow-up

The live Pinecone describe and statistics calls both returned 786 dimensions
for quickbasket-help (ready, dense, cosine, zero vectors). The configured
quickbasket namespace was absent. Live Gemini query and document probes each
returned 768. The application rejected the incompatible index before writing.
No live ingestion, search, cleanup or interruption test ran. The configured API
key values were absent from the diff. No official corpus or E1/E2 datasets
were found in the workspace. HELP_DIR, CHUNK_OVERLAP and MIN_SCORE remain unset.

Added PINECONE_INDEX_NAME fallback after reproducing the configuration failure.
Offline reruns with uv run --locked pytest -q and -p no:cacheprovider
- tests/test_rag.py --basetemp=.pytest_tmp/live4-rag-1222 passed 30 before the new cases.
- tests --ignore=tests/test_rag.py --basetemp=.pytest_tmp/live4-base-1222 passed 187.
- tests/test_rag.py -k "overlap or interrupted or incomplete or legacy" --basetemp=.pytest_tmp/live4-retry-1222 passed 7.
- tests --basetemp=.pytest_tmp/live4-final-1222 passed 220 including 33 Feature 4 cases.

Technical acceptance failed pending a compatible index and live pipeline checks.
Official acceptance remains blocked. The user override is not instructor approval.

### Feature 4 live acceptance after index correction

Technical smoke checks passed. Official acceptance remains blocked. The corrected
quickbasket-help index was ready, dense, cosine, 768 with an external embedding
field. Gemini document and query probes both returned 768. The previous SDK
received HTTP 400 on vector reads. Pinecone 11.1.0 and the Documents API now
serve this schema, using only dense ranking. No changes to chunking or publication.

- Ran temporary Python harnesses via uv run --locked python -u - against the empty
  quickbasket namespace. No production settings were changed. Temporary Markdown
  used overlap 40. Polls checked counts, IDs and fetch visibility before assertions.
- smoke-314e8b6dc0 used three files and three chunks. Counts were 0, 3, 3,
  5 after deliberately interrupting before first-chunk publication, 2 after
  updating two pages and removing one, then 0 after scoped cleanup. Both queries
  during interruption returned only the previous version. The top broken-product
  match had the Returns filename, title and Damaged goods heading. After recovery
  only Pickup and Replacement remained. The pickup query scored 0.79128.
- smoke-780029d818 used three temporary pages. Top cosine scores by intent
  were broken product refund 0.71692, debit card 0.71108, shipping cost 0.67626,
  damage photo 0.78041, reward points 0.63165, password reset 0.52414,
  cancellation 0.62566, football 0.50957, fees 0.66299, change it 0.59648.
  The first four had the expected top source, the next four were unsupported,
  and the last two were ambiguous. Final count was zero.
- Offline suite passed 221 with uv run --locked pytest -q tests --basetemp=.pytest_tmp/accept4-docs-all -p no:cacheprovider.
  Targeted rerun passed 7 with uv run --locked pytest -q tests/test_rag.py -k "overlap or interrupted or incomplete or legacy" --basetemp=.pytest_tmp/accept4-docs-focus -p no:cacheprovider.
- P1-03 closed for temporary data. Official corpus, approved overlap, E1/E2
  inputs, production cutoff, instructor disposition of K4 and Git approval remain open.

## Feature 4 conditional technical acceptance

The project owner approved conditional technical acceptance. Technical acceptance
is **PASS**. Official assignment acceptance is **BLOCKED**. No merge, branch
creation or Feature 5 implementation has been approved. The last full suite
passed 221 tests (187 Phase 1 and 34 Feature 4). Live Pinecone integration and
Gemini compatibility at 768 dimensions were verified with temporary pages.

| Issue | Current disposition |
| --- | --- |
| P0-01 | Pending official Phase 2 requirements and corpus. The Pinecone override has no confirmed instructor approval. |
| P0-02 | Production calibration pending. The provisional candidate is 0.65. MIN_SCORE remains unset. |
| P1-01 | Resolved. Chunk overlap and reconstruction passed. |
| P1-02 | Resolved and live verified. Interrupted writes kept staged records out of search. |
| P1-03 | Resolved. Live ingestion, retrieval, source checks and cleanup passed. |
| P1-04 | Git integration approval pending. The verified Phase 1 ancestor is 42d98f3. |
| P2-01 | Deferred. |

The proposed local checkpoint preserves Feature 4 separately from the starter
main. If approved, branch Feature 5 from that exact checkpoint. Keep official
corpus ingestion, E1/E2 and independent review open on Feature 4.

## Feature 4 checkpoint and Feature 5 planning

The owner approved a local checkpoint and branching before merge. Commit
`97a0b3f84b5b9490aad6e8f2378b7918a82704aa` preserves the 13 reviewed files.
The staged secret scan and whitespace check passed. Both feature branches
pointed to the same verified tree at branch creation with Phase 1 ancestor `42d98f3`.
Feature 4 remains technically accepted and officially blocked.

The provisional [Feature 5 plan](specs/phase2-05-tickets-refunds/plan.md)
awaits review. No Feature 5 code or planning commit was authorized. The earlier
221-test result belongs to Feature 4. No application tests were rerun for this
documentation-only planning step.

### Checkpoint recheck and planning review

Verified both local feature refs still point to 97a0b3f. The offline rerun
with uv run --locked --offline --no-sync pytest -q tests, a fresh temporary
base and the cache provider disabled passed 221 tests. This covers existing
behavior only. Clarified G4, G9, K7 and missing contract coverage in the
drafts. Feature 5 implementation awaits approval.

### Feature 5 Stage A verification

Owner approved planning and independent persistence work without commits.
Baseline 97a0b3f. No existing SQLite utility was found. Kept the public
Store constructor and customer workflow unchanged. Used Phase 1 history
fields only, explicit temporary files and transactional writes.

Ran uv run --offline --no-sync pytest -q -p no:cacheprovider with a unique
--basetemp under .pytest_tmp and --tb=line for each run.

- tests/test_persistence.py initially failed twice for missing SQLite support.
- tests/test_persistence.py tests/test_store.py passed 82 after ticket support.
- tests/test_persistence.py then failed three new refund tests for missing
  history, duplicate success and missing rollback support.
- tests/test_persistence.py tests/test_store.py passed 85 after refund support.
- tests passed 226 including all 221 existing cases. No live Pinecone run.

Contract-dependent work and independent acceptance remain pending. See the
prioritized issues in specs/phase2-05-tickets-refunds/plan.md.

### Phase 2 source reconciliation at f764421

Reviewed all 5 client, 7 technical and 9 guide pages. See the
[traceability matrix](specs/phase2.md) and [remaining plan](specs/phase2-05-tickets-refunds/plan.md).
The earlier no-commit instruction was followed by explicit local Stage A
checkpoint approval. Its planning and code entered Git together, a Guide
§18 sequencing exception. Preserve history. No instructor exception inferred.

uv run --locked --offline --no-sync pytest -q tests -p no:cacheprovider --basetemp=".pytest_tmp/reconcile-$([guid]::NewGuid())" -ra --junitxml=logs/reconcile.xml

226 passed in 18.53s, zero failures, skips or errors. JUnit counts were
187 inherited, 34 retrieval and 5 persistence. No live checks repeated.
Official acceptance remains open. No new implementation or Git operation
authorized beyond inspection and documentation edits.

### Dependency search and X3 SQLite test isolation

Reconciliation checkpoint 9c61600. Both project repositories share origin.
Read-only ls-remote showed only main at 1793037. Its application gitlink
a0706be is already in local history. Project files, review worktrees,
archive names, all local refs and their histories supplied no additional
authoritative Phase 2 contracts, help corpus or evaluation cases. Earlier
T10 hits describe Phase 1 task numbers. Guide §14 links are vendor resources.

Priority 0 remains T3 and customer field contracts, G8/T8/G17 clarification,
official corpus, evaluation inputs and K4 disposition. Priority 1 remains
T4/T6/T7, undefined T5/T9/T10, T11 and API contracts. See specs/phase2.md.

On the existing Feature 5 branch updated planning before tests. Per owner
scope left this iteration uncommitted. P8 §16 test isolation uses a dedicated
test-owned SQLite connection. No public store changes. Ran from project root
with uv run --locked --offline --no-sync pytest -q TARGET -p no:cacheprovider
--basetemp=".pytest_tmp/x3-$([guid]::NewGuid())" --tb=line -ra.

- tests/test_persistence.py -k X3 failed twice before implementation because
  the file-only helper called resolve on sqlite3.Connection. Five deselected.
- tests/test_persistence.py passed 7 in 3.24 seconds.
- tests passed 228 in 17.53 seconds with no skips or failures.

No live requests to model or vector providers and no official evaluation.

### Feature 6 A8 foundation

Owner approved branching directly from X3 checkpoint 1c4aa5f without merging.
Planning checkpoint b0bcd88 precedes application work. Keep implementation
uncommitted for review. Only the A8 factory slice is verified.

Both tests first errored on missing copilot.api. After implementation,
uv run --locked --offline --no-sync pytest with cache disabled and unique
temporary roots passed tests/test_api.py (2 in 0.46s) and tests excluding
test_api.py (228 in 44.25s). With dotenv disabled and provider keys empty,
Uvicorn factory startup without reload served Swagger HTML at /docs with
HTTP 200 on loopback. Server stopped. Independent review remains open.

### Feature 6B - Provisional A8 health

The Guide confirms the path. The owner approved the provisional unauthenticated
GET returning HTTP 200 application/json {"status":"ok"} for liveness only.
No provider or database calls. Leave changes uncommitted for review.

```powershell
Set-Location 'D:\SMIT-QuickBasket\SMIT-QuickBasket\quickbasket-copilot'
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/health-$([guid]::NewGuid())" --tb=line tests/test_api.py -k A8_health
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/health-$([guid]::NewGuid())" --tb=line tests
```

Focused before implementation: 2 failed (404 and absent schema path), 2 deselected in 0.87s.
After implementation: 2 passed, 2 deselected in 1.16s.
Full rerun after interruption: 232 passed in 40.43s including the previous 230.

With dotenv disabled and provider keys removed, the project interpreter ran
python -m uvicorn copilot.api:create_app --factory --host 127.0.0.1 --port 18006.
Live GET checks returned 200 for /api/health (exact JSON and content type),
/openapi.json (GET operation present) and /docs (SwaggerUIBundle present).
Stopped the verification server.

### Feature 6C - Contract review

Owner approved 6B. Committed a549b94 and verified a clean application tree.
The 25 orders lack account IDs and credential fields. No customer dataset,
authentication configuration or login tests were found in the inspected app.
Documented the proposal in specs/phase2-06-assistant-backend. No authentication
code, customer data, dependencies or public routes added. Await owner approval.

uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/auth-$([guid]::NewGuid())" --tb=line tests

232 passed in 57.28s including offline health and Swagger. No A1 tests yet.

### Feature 6C - Internal verification only

Owner approved the provisional internal contract. Added argon2-cffi 25.1.0
in the project environment and declared existing Pydantic directly. Each
authenticator snapshots injected frozen accounts and generates one dummy
hash. Unknown IDs perform verification but cannot succeed. Reject unsupported
profiles before verification. Hashes are excluded from account repr and dumps.
No persistent records, HTTP changes, session issuance or provider calls.

PowerShell commands from the application root, using a fresh directory per run

```powershell
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/auth-$([guid]::NewGuid())" --tb=line tests/test_auth.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/auth-$([guid]::NewGuid())" --tb=line tests/test_api.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/auth-$([guid]::NewGuid())" --tb=line tests
```

First authentication run failed at collection in 3.49s because copilot.auth
was absent. Repeating after implementation passed 7 in 10.50s. API checks
passed 4 in 1.21s. Full regression passed 239 in 61.01s including the original
232. Dummy verification was checked by call inspection without timing claims.
Official A1 login and A3 session checks remain open. No commit authorized.

### Feature 6D - Provisional session and login API

Owner approved 6C checkpoint 62781dd. Clean application status after commit.
Git reported loose object unlink warnings. Connectivity check passed.
No 6D commit authorized. See the 6D spec for G16 and provisional settings.

PowerShell from the application directory

```powershell
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/session-$([guid]::NewGuid())" --tb=line tests/test_sessions.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/session-$([guid]::NewGuid())" --tb=line tests/test_sessions.py tests/test_api.py tests/test_auth.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/session-$([guid]::NewGuid())" --tb=line tests
```

RED collection failed on absent current_customer (0.87s). First focused run
passed 20 in 6.21s. After adding default lifetime, rolling window and concurrent
login checks, focused passed 23 in 5.84s. Full suite passed 251 in 26.51s
including 239 prior tests. Synthetic account success used TestClient only.

Live project Python ran -m uvicorn copilot.api:create_app --factory
--no-proxy-headers --host 127.0.0.1 --port 18006 with dotenv disabled and
Gemini, Google and Pinecone keys removed. Health, Swagger UI and OpenAPI
returned 200. Verified login and logout operations and HTTP Bearer scheme.
Empty-source login and unauthenticated logout returned 401. Server stopped.

### Feature 6E - Authenticated product search

Owner approved 6D checkpoint 6478fcc. Verified clean application status.
The separate customer_turn receives the trusted Sessions object, token, text
and Store.find_products. No staff ticket middleware or shared chat history.
One tool only. No route, provider configuration or staff changes.

```powershell
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/customer-$([guid]::NewGuid())" --tb=line tests/test_customer_agent.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/customer-$([guid]::NewGuid())" --tb=line tests
```

RED missing copilot.customer_agent at collection (0.87s). GREEN 16 in 10.45s
and 267 total in 107.05s. After adding the exact registry and mid-turn
revocation check, 17 passed in 10.55s and 268 passed in 102.70s.
Separate live Gemini check used configured get_model with Groq disabled for
the verification process, a synthetic session and SKU F-101. The search
returned F-101 and the answer contained banana and 220. No live RAG call.
A4 remains partial. No 6E commit authorized.

### Feature 6F - Customer help integration

Owner approved 6E checkpoint 417833a. Verified a clean application tree.
No new dependency, environment edit, chat route or 6F commit. See Feature 6
spec for opt-in retrieval and the terminal evidence boundary.

PowerShell from the application directory

```powershell
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/help-$([guid]::NewGuid())" --tb=line tests/test_customer_rag.py tests/test_customer_agent.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/help-$([guid]::NewGuid())" --tb=line tests/test_customer_rag.py tests/test_customer_agent.py tests/test_rag.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/help-$([guid]::NewGuid())" --tb=line tests
```

RED missing copilot.help_search at collection in 1.90s. Adjusted 6E registry,
override, revocation and product rendering assertions for the new contract.
Corrected matcher encoding, rejected tool fallback and the original ingestion
settings validation order. GREEN focused 67 passed in 22.09s. Complete suite
284 passed in 103.74s (268 existing cases plus 16 new cases).

Live smoke via uv run --locked --offline --no-sync python -u - with Gemini
embeddings and Pinecone quickbasket-help. First embedding failed before writes.
A 768-dimensional retry passed. Used two fictional Markdown sections and a
test-only cutoff of 0.74 in qb-6f-3a2420e93b8d4304b29bab04a06cec70.
The authenticated policy path called search_help, returned violet gate 17
with Fictional comet guide / Moon boxes (0.8912), declined an unrelated
question and rejected a confirmed retrieved malicious instruction. No chat
model authored the excerpts. Deleted only the temporary namespace and verified
absence in index statistics. Production quickbasket namespace untouched.

### Feature 6G - Authenticated chat

Owner approved 6F checkpoint 2f68774. Application tree clean after commit.
No 6G commit authorized. Updated two earlier assertions about route presence.
The 6F text wrapper remains available. The API projects verified citations
without score. See Feature 6 plan for isolated manual instructions.

PowerShell from the application root

```powershell
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/chat-$([guid]::NewGuid())" --tb=line tests/test_chat.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/chat-$([guid]::NewGuid())" --tb=line tests/test_chat.py tests/test_customer_agent.py tests/test_customer_rag.py tests/test_sessions.py tests/test_api.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/chat-$([guid]::NewGuid())" --tb=line tests
```

RED missing copilot.chat at collection in 1.67s. Initial focused suite passed
59 in 9.61s. After adding cleanup, revocation and schema checks, focused passed
62 in 9.02s. Full suite passed 297 in 26.17s including 284 previous cases.

Two temporary loopback Uvicorn apps via uv run --locked --offline --no-sync
python -u - with generated synthetic credentials. First used FakeChatModel,
FakeEmbedding and FakeIndex. Second used Gemini chat (Groq disabled), Gemini
768-dimensional embeddings and quickbasket-help in a unique namespace
qb-6g-c6483bd6701c4a3793b42a7fdbc9443e. Synthetic cutoff 0.74 only.
Both verified health, Swagger, OpenAPI Bearer scheme, login, three HTTP 200
chat responses (F-101 bananas at 220, cited fictional moon pickup, unrelated
policy referral), logout 204 and revoked chat 401. Servers stopped. Deleted
only the new namespace and confirmed absence. No production knowledge changes.

### 5B - Trusted ownership and order status

Confirmed 6G acceptance against code, recorded live evidence and 297 tests
passing in 27.06s. Committed 596d364 and verified clean application status.
Created feature/phase2-05b-customer-ownership directly from the 6G checkpoint.
No 5B commit authorized. The owner approved provisional explicit links.
See the 5B spec for the status-only projection and fail-closed startup.

PowerShell commands from the application root

```powershell
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/ownership-$([guid]::NewGuid())" --tb=line tests/test_ownership.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/ownership-$([guid]::NewGuid())" --tb=line tests/test_ownership.py tests/test_customer_agent.py tests/test_chat.py tests/test_customer_rag.py
uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/ownership-$([guid]::NewGuid())" --tb=line tests
```

RED collection failed on missing copilot.ownership in 2.28s. Initial focused
51 passed. Additional tests caught an order question reaching retrieval after
model setup failure (1 failed, 8 passed). Blocked that fallback. Final focused
55 passed in 6.58s. Full 306 passed in 27.80s including the 297 prior cases
with updated registry and invalid get_order argument assertions.

Live Gemini via TestClient and temporary synthetic orders, accounts and product.
Customer A received the correct packed status. A subsequent assertion failed
before HTTP status capture. The retry used test-only HTTP deadline 90s and
provider timeout 45s. A requesting B's order reached the scoped tool once and
received the generic denial. B received the correct cancelled status. Product
price verified with Gemini. In-memory fake retrieval returned a cited fictional
answer. No Pinecone access or lasting credentials. Normal timeout unchanged.

## 5C - Customer ticket verification

The provisional T3/T4/T6/T7 and A4/A7/K7 criteria are in the two 5C specs.
Pass a file-backed Store._open_sqlite(path) as ticket_store to create_app
for threaded chat. Configure trusted accounts and order links separately.
Use "Create ticket: Missing apples", "List my tickets" and "Show ticket T-0001"
with the returned ID. Chat renders only ID, category and status. Staff use
TicketService.staff_ticket then staff_update with revision and trusted actor.
No staff authorization endpoint or external delivery is provided.

RED tests/test_tickets.py failed collection before copilot.tickets existed.
The first integration run had 148 passes and one failure for invalid tool input.
Additional tests exposed lost order authorization and fake IDs in excerpts.
Reads now recheck linked orders and the evidence filter excludes ticket IDs
and command patterns. Stored ticket details never come from retrieved text.

GREEN from quickbasket-copilot in PowerShell

    uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/tickets-$([guid]::NewGuid())" --tb=line tests/test_tickets.py tests/test_customer_agent.py tests/test_chat.py tests/test_ownership.py tests/test_customer_rag.py tests/test_persistence.py tests/test_store.py
    uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/tickets-$([guid]::NewGuid())" --tb=line tests

151 focused passed in 7.39s. All 315 passed in 24.30s (306 baseline plus
nine grouped tests). Two existing test files reflect the expanded registry.
Live Gemini via TestClient with two temporary synthetic accounts verified
owner detail, listing and cross-owner denial. Direct commands persisted one
SQLite ticket across two identical requests. Unsupported policy fallback
created none. No notification claims, Pinecone writes or retained test DB.

## 5D - Refund request verification

5C checkpoint bf47472ed9e64e7d16fe162ad82fcedf28e64158. User authorized
provisional human review only. See the two 5D specs and specs/phase2.md.
RED missing copilot.refunds, then two chat integration failures. A forced
receipt mismatch exposed a false completion and an edited quote retained
its original validity. Added persisted receipt verification with rollback
and reference consumption even on attempted term changes. The first chat
RED run reached the existing model path without a test patch. Final chat
tests isolate that path and use fake models or direct commands.

GREEN from quickbasket-copilot in PowerShell

    uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/tickets-$([guid]::NewGuid())" --tb=line tests/test_tickets.py tests/test_customer_agent.py tests/test_chat.py tests/test_ownership.py tests/test_customer_rag.py tests/test_persistence.py tests/test_store.py tests/test_refunds.py
    uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/tickets-$([guid]::NewGuid())" --tb=line tests

170 focused passed in 11.94s. All 334 passed in 84.95s, including the 315
baseline cases, 18 refund cases and an extra RAG injection case.

Live TestClient with temporary synthetic accounts and SQLite. Configured
Gemini verified owner preview Rs 520 and cross-owner denial. First script
later stopped at an assertion. Diagnostic retry used direct preview and
confirmation, verified one pending RR row, replay denial and HTTP 200 for
Gemini override attempt with zero refunds. Separate fixture approval and
local execution recorded a single Rs 520 receipt. Temporary DB removed.
Final edited-reference hardening verified offline. No real payments.

## 6H - Ticket REST verification

5D checkpoint f57293a1b7336d1f311892db38d0f7b50a5db737. See 6H spec for
provisional A8 contract and process-local limits. Nine tests failed before
routes existed. Updated two older route registry checks. A new configurable
window test exposed a chat bypass. Moved admission to the common ticket
service. Existing login peer guard uses the same algorithm with separate state.

PowerShell in quickbasket-copilot

    uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/tickets-$([guid]::NewGuid())" --tb=line tests/test_ticket_api.py tests/test_tickets.py tests/test_sessions.py tests/test_customer_agent.py tests/test_chat.py tests/test_api.py tests/test_refunds.py --tb=no
    uv run --locked --offline --no-sync pytest -q -p no:cacheprovider --basetemp=".pytest_tmp/tickets-$([guid]::NewGuid())" --tb=line tests --tb=no

84 focused passed in 36.83s. All 345 passed in 69.95s (334 prior, 11 new).
Temporary loopback Uvicorn with random port and temporary file-backed SQLite
verified health, docs, OpenAPI Bearer declarations, two synthetic logins,
POST 201 then duplicate 200, scoped listing/detail, identical foreign and
unknown 404, chat reads and cross-interface duplicates, logout 204 and all
three revoked calls 401. Provider factories remained unused. Server stopped
and temporary database removed. No live AI verification needed.

## Milestone 1 - 6I and 7

6H checkpoint 2e6aaa4fffe6ca90b716feafcac381918ccb6984. RED missing
copilot.demo, then missing web entry point. Integrated the existing search
provider lazily and exposed ticket creation time from revision zero. Normal
startup has no demo accounts. Same-origin hosting and a local dev proxy keep
provider credentials on the backend. Updated two existing ticket assertions
for the additional REST timestamp. Browser selectors scoped to exact ticket
text after hidden chat messages also matched.

Final checks from repository root (see README for installation)
- MIN_SCORE unset for offline verification. Project python -m pytest -q
  -p no:cacheprovider with fresh basetemp passed 346 in 82.73s.
- Frontend npm run typecheck, lint and build passed. npm test passed three
  mocked Chrome journeys. npm reported ESLint 9 support deprecation.
- uv run --offline --locked --no-sync python -m tests.browser_demo passed
  against production assets on loopback. Verified invalid login, ownership,
  product and order tools, cited synthetic help and fallback, chat and REST
  tickets, confirmed pending refund without issuance, logout, reload and
  mobile isolation. Captures at 1440x920, 768x1024 and 390x844.
- No live external model or vector calls needed. Official gaps in specs/phase2.md.

## Milestone 2 - Feature 8 development verification, 2026-12-23

Found both branches at 7f09fdc3a19f4d665f2fde9149c71a30da012832.
Retained pending Feature 8 controls, tests and bounded live evidence.
No duplicate provider run. User requested one uncommitted milestone,
superseding per-task commits. Independent acceptance remains open.

- Added explicit browser coverage of Markdown links. Verified inherited G15
  window across sessions, pasted token masking and retrieved receipt filtering.
  No prior failing run for those pending changes independently established.
- Backend 352 passed in 102.86s including 346 existing tests. No removals.
  Frontend typecheck, lint, build and four mock Chrome tests passed.
  Reused the verified test server after a teardown stall. Closed it afterward.
  Isolated browser_demo passed separately with project Python and compiled
  assets. Six screenshots under frontend/evidence. SQLite verified two tickets,
  one pending request and zero issued refunds.
- uv lock --check --offline passed. uv audit --locked reported no known
  vulnerabilities in 71 packages. npm audit reported zero. Focused scan of
  132 tracked, pending and built files against three configured values and
  common key formats found no matches. .env ignored. No dependency changes.
- [Results and timings](evals/results/REPORT.md) separate the fresh offline
  runs from saved live samples. [Outstanding decisions](specs/phase2.md#milestone-1).

## Milestone 3 - 2026-12-25

User accepted Milestones 1 and 2. Preserved 8bfec8c on
feature/phase2-quality-and-evaluation and branched release/quickbasket-phase2.
Clean local clone passed 352 Python tests with unique --basetemp, four Chrome
tests, typecheck, lint, build, offline retrieval and agent scoring and a
focused integrated Chrome smoke. No live reruns. See [release evidence](docs/RELEASE.md)
for scope, ancestry, independent checks and publication restrictions.
Milestone 3 remains uncommitted pending approval.

## 2026-12-26 Customer chat correction
Owner requested implementation of proposed backend fixes after both prompts returned the help fallback. Use the release branch as base. Independent checks remain open.
RED reproduced help fallback on administrator override and missing order ID. GREEN uv run --locked pytest -q --tb=short --basetemp=.pytest_tmp/chat_green_1226 passed 360 tests including eight new checks. Independent browser review remains open.
