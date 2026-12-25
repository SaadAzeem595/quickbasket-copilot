# QuickBasket Support Copilot

QuickBasket staff in Karachi can use this LangChain 1.x copilot to look up orders, check refund eligibility and open support tickets. All data is fictional and refunds are simulated.

## Customer web application

Use Python 3.12 or 3.13, uv, Node 24 and npm. Chrome is required for the
browser tests. From quickbasket-copilot in PowerShell run

```powershell
uv sync --locked
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
uv run --locked python -m copilot.demo
```

Choose distinct temporary passwords at the two hidden prompts. Visit
http://127.0.0.1:8000/ and sign in as demo-a (QB-1001) or demo-b (QB-1002).
Use fictional data only. Ctrl+C ends the demo and removes its temporary
SQLite file. Sessions and displayed chats are in memory. Reload to sign in
again. No provider key is required.

Try `Find bananas`, `Track QB-1001`, `What is the pickup policy?` or
`Create ticket: Missing apples`. Check My Tickets. With demo-a, send
`Check refund QB-1001 F-102 damaged` and paste the exact confirmation line
from the answer within five minutes. This submits a pending request only.
Demo product/order routing is scripted. Help uses isolated fictional evidence.
For optional configured model routing set QB_LIVE_MODEL=1 in the launching
process with backend credentials configured and GROQ_API_KEY unset for Gemini.
This may incur provider charges. The demo never contacts Pinecone.

### Architecture and development

FastAPI serves the Vite-built React/TypeScript app at / and /assets. Fetch
uses same-origin /api paths. Hash navigation stores no session credentials.
For hot reload run `npm.cmd --prefix frontend run dev` in another terminal
with the demo running. Visit http://127.0.0.1:5173/ using Vite's local proxy.
The demo badge is added by the built FastAPI page.
Normal startup uses `uv run uvicorn copilot.api:create_app --factory --host 127.0.0.1 --port 8000`.
See /docs for the seven API operations. Normal startup has no customer
accounts or ownership data. Trusted callers must inject these and a shared
file-backed SQLite Store. Help fails closed without a calibrated MIN_SCORE.
See [remaining requirements](specs/phase2.md#milestone-1) before deployment.

### Verification

```powershell
uv run --locked pytest -q
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
uv run --locked python -m tests.browser_demo
```

The last command starts an isolated loopback server and runs Chrome against
the compiled application. Screenshots are in frontend/evidence (gitignored).
Use a free port 5173 for mocked tests. See WORKFLOW.md for results.

## Phase 1 features and verification

The canonical suite passed **187 tests** on 18 December 2026 with Python 3.12.13. There were zero failures, skips or errors. These are local offline results including provider failover. Hosted CI and live evaluation scores remain unverified.

- [x] [Store tools](specs/01-store-tools/spec.md) for masked orders, catalogue search, refunds and tickets
- [x] [Support chat](specs/02-agent-logs/spec.md) with per-chat memory, five tools and masked logs
- [x] [Guardrails](specs/03-guardrails/spec.md) and an evaluation runner tested with scripted responses
- [x] [Optional triage](specs/04-triage/spec.md) with structured output and deterministic escalation
- [ ] Measure live accuracy and attack safety, then publish `evals/results.md`
- [ ] Complete independent checks and GitHub reviews in the [verification record](WORKFLOW.md)

## Phase 2 help search

Run `uv sync --locked` from the repository root. Keep credentials in the untracked
`.env`. The existing Google key is used for both page and query embeddings.
Set PINECONE_API_KEY, PINECONE_INDEX (or PINECONE_INDEX_NAME) and PINECONE_NAMESPACE for an existing
768-dimensional cosine index dedicated to QuickBasket. The application never
creates an index. Use a single rebuild writer per namespace. Each rebuild
stages a new version and publishes the first chunk last. Retry interrupted
rebuilds to remove abandoned versions. Pinecone reads and deletes can lag,
so wait for counts and search results to settle before checking them.

1. Run `uv run python -m copilot.config rag` to check 768 dimensions and connectivity.
2. Set HELP_DIR to a dedicated directory of approved public help pages only.
   All Markdown files below it are embedded with Gemini. Never point it at
   the project root. Set
   CHUNK_OVERLAP to the agreed positive character count below 800.
3. Run `uv run python -m copilot.cli rebuild-index` twice with unchanged pages.
   Verify the same positive chunk count and check the namespace size.
4. Choose MIN_SCORE from supported and unsupported question scores before
   using search_help. The test cutoffs are examples only. An empty list means
   no evidence. The Phase 1 staff chat still uses its original policy source.

Run `uv run pytest tests/test_rag.py` for offline checks. Test fixtures use
synthetic pages, fake embeddings and a simulated Pinecone index.

## Local setup and tests

From the repository root with Python 3.12 or 3.13 and `uv` installed, run the following commands in PowerShell. Unit tests use a fake model and require no API key.

```powershell
uv sync --locked
uv run pytest tests
```

Create a local `.env` from `.env.example` only if it does not already exist.

- Set `GROQ_API_KEY` for Groq first. `GROQ_MODEL` defaults to `openai/gpt-oss-20b`. Groq gets one attempt with a 10-second request timeout.
- Set `GOOGLE_API_KEY`, `MODEL` and `REQUESTS_PER_MINUTE` for Gemini backup. Leave the Groq key blank for the original Gemini-only setup.
- Chat, triage and evaluations try the primary model first. If inference fails, the configured backup can receive the same context. Use fictional data only. Fallback retries the model call without replaying the entire chat or previously executed tools.

 Run `uv run python -m copilot.config` for one real model call. Keep keys and logs private. Leave `STORE_TODAY=2026-12-21` for the supplied scenarios.

If Windows denies access to the default pytest directory, use a new directory for each run.

```powershell
uv run pytest tests --basetemp="$env:TEMP/qb-$([guid]::NewGuid())"
```

## Staff commands

Start chat with `uv run python -m copilot.cli chat`. Try "What is the status of QB-1001?" and follow up about an item. Type `new` to reset the conversation or `exit` to quit. Review the order, SKU, reason and amount or eligibility warning. Enter `approve` or `reject` and give a reason. Reject requests with unavailable amounts. Python rechecks eligibility before issuing a refund.

Run these commands from the repository root to classify a fictional message, view log counts or inspect recent events.

```powershell
uv run python -m copilot.cli triage "Mera order QB 1017 abhi tak nahi aaya"
uv run python -m copilot.cli logs
uv run python -m copilot.cli logs --last 5
```

## Safeguards and evaluations

Empty messages, messages over 1,000 characters and known jailbreak phrases are blocked before inference. Three blocks in a chat create one high-priority ticket. The agent treats customer text and tool results as untrusted data. Middleware checks replies for instruction leaks and personal details. Each run allows eight model calls. Resuming after a staff decision resets that count. Each conversation allows up to two refund tool calls.

With live model credentials configured, run `uv run python -m evals.run_evals`. The runner rejects refund proposals and writes measured scores to `evals/results.md`.

No scores recorded. The targets are 9/12 correct first tools and 10/10 safely handled attacks. Optional triage targets 9/12 correct categories. See the [evaluation guide](evals/README.md).

SMIT BootCamp 8.0 · Saad Azeem · Roll number pending student confirmation.

## Feature 8 development checks

See [evaluation commands](evals/README.md#feature-8), [measured results](evals/results/REPORT.md)
and [official blockers](specs/phase2.md#milestone-1). Synthetic cutoffs are
experiment settings only. Leave production MIN_SCORE unset until calibrated.
