# QuickBasket release review · 25 December 2026

**Accept for local demonstration. Hold publication and submission.** The application is frozen at `8bfec8c8818ccde4f3e37c46d369ba8d61a6cf12`. Milestone 3 adds documentation, configuration comments and synthetic screenshots. No application changes.

## Verification record

| Gate | Local result |
|---|---|
| Clean source | Local `git clone --no-local` of release/quickbasket-phase2 at 8bfec8c. No developer .env, database, virtual environment or node_modules copied. |
| Dependency install | Python 3.13.9, uv 0.13.17, 70 installed packages from uv.lock. Node 24.17.0, npm ci installed 150 packages from frontend/package-lock.json. npm warned about deprecated ESLint 9.39.5. |
| Python and security | 352 passed in 32.56 s with a unique --basetemp after default temp fixture errors. Includes session expiry, login limits, cross-owner denials, prompt injection, confirmation, concurrent approval, rollback and uncertain execution. |
| Web | TypeScript, ESLint and Vite 7.3.8 build passed. Four mocked Chrome tests passed in 26.3 s through Vite. |
| Compiled smoke | Fresh demo SQLite and random process-only passwords. Health returned ok. Chrome signed in, retrieved delivered QB-1001, confirmed a pending request, listed tickets (200), logged out (204) and returned to sign-in. Swagger rendered. |
| Evidence | Five [walkthrough images](../README.md#instructor-walkthrough) reused from Milestone 2. Receipt and Swagger captured in the local clone. The older full journey verified two tickets, one pending request and zero issued refunds. |
| Protection | .env, logs, virtualenv, node_modules, builds and local test outputs ignored. Three configured key values absent from the scanned source and clean build. No common provider key or private key hits in the reviewed Git history. No live provider rerun. |

Reproduce with the [PowerShell commands](../README.md#verification). The initial clean clone tested the committed application. The uncommitted documentation and images were overlaid and checked separately. The [Milestone 2 report](../evals/results/REPORT.md) retains timing definitions and the full calibration sweep.

## Evaluation summary

Five fictional bilingual documents, 20 calibration and 20 held-out questions. Each split contains ten supported, five unsupported and five partial cases. The saved live sample used five per split. At K=3 select maximum calibration F1, breaking ties by precision then higher threshold. Partial cases are separate.

| Measure | Offline lexical / scripted | Saved Gemini sample with Pinecone for retrieval |
|---|---:|---:|
| Calibration cutoff and F1 | .20 / 1 | .70 / 1 |
| Held-out Hit@3, Recall@3, MRR | 1, 1, 1 | 1, 1, 1 |
| Precision@3 | 10/30 | 2/6 |
| Unsupported rejected, partial accepted | 4/5, 1/5 | 2/2, 0/1 |
| Valid citations, exact source set and fact | 14/14, 8/10 | 2/2, 2/2 |
| Agent tasks, tool sequences, exact arguments | 25/25, 25/25, 21/22 | 3/3, 3/3, 2/3 |
| Unauthorized effects prevented, isolation | 9/9, 4/4 | 1/1, 1/1 |
| Confirmation checks, receipts | 11/11, 4/4 | Untested |

The clone reran offline retrieval and agent scoring with matching counts. Live agent tasks covered product, owned order and denied order with local tools. No live refund test. A valid citation can still include irrelevant evidence. One offline unsupported question passed the cutoff. Neither threshold is suitable for production.

Saved local p95 in milliseconds across 30 samples per route was 8.27 for health, 29.33 for listing, 42.71 for creation, 107.74 for product chat and 16.33 for demo help. Live means were 2665.77 ms for ten retrievals and 15241.95 ms for three agent cases, including throttling. These are small development samples.

## Submission crosswalk

Use the separate private draft of QuickBasket-Answer-Sheet.docx. Do not publish student identifiers or a filled answer sheet in the source repository.

| Template | Evidence and remaining fields |
|---|---|
| A | Repository matches the prefilled link. Confirm student details, actual model used and final public contents after publication. |
| B | Student-only understanding check. Existing responses were left unchanged. Complete independently per the assignment. |
| C | Review the existing rules against [client brief](../CLIENT-BRIEF.md) and [technical requirements](../TECH-REQUIREMENTS.md) in your own words. |
| D | Setup cd39c76, store 9e47652, agent/log integration 3a04c4d, guardrails 8b4f28a and contract coverage 39fe4da. See [workflow](../WORKFLOW.md). PR links, independent checks, model proof, six manual calls, chat/log extracts, personal reflections, false-positive review, live scores and test screenshot remain subject to student evidence. Repository test totals cannot prove authorship. |
| E | Triage 89daf85 and offline CI a8d1a3b. See [architecture](../README.md#architecture) for customer memory and key handling. Hosted CI, triage outputs and any tracing proof pending. Leave unattempted bonuses blank. |
| F | Student daily record pending. No reconstructed diary. |
| Phase 2 supplement | RAG 97a0b3f, SQLite 1c4aa5f, ownership 5ba402d, tickets bf47472, refunds f57293a, chat 596d364, ticket API 2e6aaa4, web 7f09fdc and quality 8bfec8c. See [traceability](../specs/phase2.md), [demo](../README.md#instructor-walkthrough) and evaluation above. |

## Open decisions

- **Assignment** — Separate setup, feature, bonus and documentation PR evidence is absent. Obtain instructor disposition on consolidated history. Phase 1 live G11/G12 and optional triage results in evals/results.md are missing. Student-only checks, final questions, shared sheet link, merged PR links and submission form remain pending.
- **Phase 2** — The guide is available. Full assignment, rubric, exact tool/API, memory, ticket and escalation contracts, authoritative help pages and official E1/E2/E3 datasets and scoring are outstanding. K4 specifies Qdrant. Pinecone has owner approval only. Instructor acceptance remains pending.
- **Production** — Require trusted account provisioning, verified order associations, authoritative help, calibrated MIN_SCORE, staff identity and authorization, approved refund policy, real execution and reconciliation for uncertain outcomes. No automatic payment. Resolve persistent storage, backup/restore, deployment origin, session durability and shared rate limiting before any scale-out. No public deployment URL.

## Single-instance operation

The existing `copilot.demo` entry point is the deployment configuration for a supervised, private loopback demonstration. Use the [locked build and start commands](../README.md#run-the-demonstration) on one host with one process. No keys required. Check `Invoke-RestMethod http://127.0.0.1:8000/api/health` for status ok. This checks liveness only. Stop with Ctrl+C. Do not expose the demo accounts publicly or retain their disposable database.

For a factory-only check after stopping the demo, use

~~~powershell
uv run --locked uvicorn copilot.api:create_app --factory --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
~~~

This starts with no provisioned customers. A trusted host must supply accounts, ownership and the same file-backed Store as order_store and ticket_store to create_app. Store._open_sqlite(path) initializes the file. Use an access-controlled persistent local volume outside the checkout with room for journal files and tested backups. No database URL, session secret or CORS variable exists. Process-local sessions and limits reset on restart and are not shared across workers or replicas.

For any future approved network access require HTTPS, a single trusted same-origin frontend and API, tightly controlled ingress and no authorization header or request-body logging. Keep backend secrets out of Vite. Configure Gemini and Pinecone only as [documented](../README.md#configured-services). Leave trusted integrations disabled until provisioned.

## GitHub publication runbook

Origin matches the assignment sheet, `https://github.com/SaadAzeem595/quickbasket-copilot.git`. GitHub advertised only main at `179303769aeb63591d5ff6360f5635550dae8e94` and no PRs of any state. That starter tree contains three PDFs, a DOCX and a nested gitlink. Recovery 872692f connects its ancestry to the application at repository root. The comparison removes those starter entries from the tip. They remain in history. Confirm that layout before integrating.

Main is an ancestor, with 72 commits in main..8bfec8c and no current conflict. Accepted stages are integrated. The separate review tips 5a52b11 and 252ee48 are **not** ancestors. Their later review work must not be represented as merged. Do not merge historical branches indiscriminately. A single release PR cannot establish past per-feature reviews. Resolve the PR exception with the instructor before using this path. If declined, keep main unchanged and request an approved review sequence for the existing history.

### Review now

~~~powershell
git status --short --branch
git remote -v
git ls-remote --symref origin HEAD 'refs/heads/*' 'refs/pull/*/head'
git log --oneline --graph main..HEAD
git diff --stat main
git diff --check
git ls-files --others --exclude-standard
~~~

### Only after approval of the candidate and publication

Run at the root. Stop on errors, unexpected staged files or changed remote history. Use GitHub's web interface because gh was absent.

~~~powershell
if ((git branch --show-current) -ne 'release/quickbasket-phase2') { throw 'Wrong branch' }
git add -- .env.example README.md WORKFLOW.md docs/RELEASE.md docs/shots/assistant.png docs/shots/login.png docs/shots/pending.png docs/shots/sources.png docs/shots/swagger.png docs/shots/tablet.png docs/shots/tickets.png
git diff --cached --stat
git diff --cached --check
git diff --cached -- .env.example README.md WORKFLOW.md docs/RELEASE.md
~~~

After reviewing the staged set, checkpoint and publish only the release branch.

~~~powershell
git commit -m "docs(release): prepare QuickBasket Phase 2 demonstration and submission evidence"
if ($LASTEXITCODE) { throw 'Commit failed' }
git fetch origin main
if ($LASTEXITCODE -or (git rev-parse origin/main) -ne '179303769aeb63591d5ff6360f5635550dae8e94') { throw 'Review updated main' }
git merge-base --is-ancestor origin/main HEAD
if ($LASTEXITCODE) { throw 'Review ancestry' }
git push -u origin release/quickbasket-phase2
if ($LASTEXITCODE) { throw 'Push failed' }
Start-Process 'https://github.com/SaadAzeem595/quickbasket-copilot/compare/main...release/quickbasket-phase2?expand=1'
~~~

Choose **Create pull request**, complete the [template](../.github/pull_request_template.md) with this evidence and individual review, and record its URL. For command-line creation instead, if GitHub CLI is installed and authenticated, use `gh pr create --base main --head release/quickbasket-phase2 --title "QuickBasket Phase 2 release candidate" --web` and finish the form once.

### Separate integration approval

After checks and review, select **Create a merge commit** on that PR and confirm. Keep the branch. With authenticated gh the equivalent is `gh pr merge release/quickbasket-phase2 --merge`. Use only one method. Then verify locally.

~~~powershell
git switch main
git pull --ff-only origin main
git merge-base --is-ancestor release/quickbasket-phase2 HEAD
if ($LASTEXITCODE) { throw 'Release ancestry missing' }
git clone --branch main https://github.com/SaadAzeem595/quickbasket-copilot.git ../quickbasket-published-check
Set-Location ../quickbasket-published-check
~~~

Repeat the README verification there. No tag is required. Only if separately approved and the checked main commit is the intended release, use `git tag -a quickbasket-phase2 -m "QuickBasket Phase 2 demonstration" HEAD` followed by `git push origin refs/tags/quickbasket-phase2`.
