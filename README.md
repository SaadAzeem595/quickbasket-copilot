# QuickBasket Support Copilot

Karachi support staff need to answer order questions without disclosing another customer's details or paying twice for a damaged item. QuickBasket combines a staff CLI with a customer assistant, cited help and a ticket dashboard. Python checks ownership and refund rules. All supplied examples are fictional.

**Local demonstration candidate** · [Release evidence and submission status](docs/RELEASE.md) · [Evaluation report](evals/results/REPORT.md) · [Specifications](specs/phase2.md)

## Run the demonstration

Use Windows PowerShell from the repository root. Install Python 3.12 or 3.13, uv with lockfile support, and Node.js 24 with npm. Chrome is required for Playwright. Verified with Python 3.13.9, uv 0.13.17 and Node 24.17.0. If uv is missing, run `winget install --id astral-sh.uv -e` and reopen PowerShell.

~~~powershell
uv sync --locked
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
$env:QB_LIVE_MODEL = '0'
uv run --locked python -m copilot.demo
~~~

Use a clean shell without demo password overrides. Enter two different temporary passwords when prompted. No .env, API key, index or database setup is needed. The demo creates a disposable SQLite file and two Argon2id accounts. Ctrl+C ends the session and removes the database on normal shutdown. Build before starting FastAPI so it can serve the compiled app. For hot reload use `npm.cmd --prefix frontend run dev` in another terminal and visit http://127.0.0.1:5173. Vite proxies /api to port 8000.

### Instructor walkthrough

1. Open [the app](http://127.0.0.1:8000/) and sign in as `demo-a`. Compare the [login](docs/shots/login.png) and [assistant](docs/shots/assistant.png).
2. Send `Find bananas`, `Track QB-1001` and `Track QB-1002`. The second order belongs to demo-b and is unavailable. Ask `What is the pickup policy?` and expand [the cited answer](docs/shots/sources.png). The demo scripts routing and uses a fictional guide.
3. Send `Create ticket: Missing apples`. Open [My Tickets](docs/shots/tickets.png), create a complaint about damaged packaging for QB-1001 and open its [details](docs/shots/tablet.png).
4. Send `Check refund QB-1001 F-102 damaged`. Paste the exact confirmation line within five minutes. Verify [pending approval](docs/shots/pending.png), then log out. No payment occurs.
5. Inspect [Swagger](http://127.0.0.1:8000/docs) or the [captured operations](docs/shots/swagger.png). Swagger UI may need network access for its assets.

## Architecture

~~~mermaid
flowchart LR
  UI[React 19 / TypeScript / Vite] --> API[FastAPI]
  API --> Auth[Argon2id and opaque sessions]
  Auth --> Agent[Customer agent and guardrails]
  API -->|authenticated tickets| Scope[Ownership checks and services]
  Agent --> Scope
  Scope --> DB[(SQLite)]
  Agent --> Help[Help search and citation filters]
  Help --> PC[Pinecone]
  Help -->|embeddings| Gemini
  Agent -->|configured model| Gemini
  Staff[Staff CLI and LangChain] -->|configured model| Gemini
  Staff --> Review[Human review and Python store rules]
  Eval[Offline evaluations] -->|scripted models and fixtures| Agent
~~~

The diagram shows configured provider paths. The default demo injects local substitutes. The separate Phase 1 CLI supports threaded follow-ups, masked JSONL logs, triage and interruptible refund review. It does not operate the customer approval queue.

| Seven FastAPI operations | Access |
|---|---|
| GET `/api/health`, POST `/api/login` | Public health and credential check |
| POST `/api/logout`, POST `/api/chat` | Bearer session |
| GET and POST `/api/tickets`, GET `/api/tickets/{ticket_id}` | Customer-scoped list, create and detail |

The server stores token digests with a default one-hour lifetime. Logout revokes the session. Reload clears browser memory. Five failed logins lock the identity for ten minutes. Chat has burst limits and a 20-message window per customer per ten minutes. The server derives identity from the session and rechecks linked orders. Customer conversation history stays in the current page.

| Eight provisional customer tools | Behaviour |
|---|---|
| `find_products`, `get_order` | Search the catalogue or return an owned order's status. |
| `search_help` | Use the original question, filter evidence and render attributed excerpts. |
| `create_ticket`, `list_tickets`, `get_ticket` | Validate explicit creation and scope reads to the customer. |
| `check_refund`, `issue_refund` | Preview eligibility and submit an explicitly confirmed request for staff review. |

Explicit ticket and refund commands can bypass model routing. Internal ticket transitions are OPEN → IN_PROGRESS → RESOLVED → CLOSED. Resolved tickets can return to IN_PROGRESS. Customer refunds start at PENDING_APPROVAL. A separate internal staff decision rejects or approves the request. Only approved requests can enter simulated execution. The service tracks failures and uncertain outcomes. No public staff or payment endpoint exists.

## Configured services

Keep secrets on the backend. For optional staff or provider work only, run
`if (!(Test-Path .env)) { Copy-Item .env.example .env }` and edit the local copy. See [.env.example](.env.example) for settings and [deployment boundaries](docs/RELEASE.md#single-instance-operation).

- Set GOOGLE_API_KEY, MODEL and REQUESTS_PER_MINUTE for Gemini. Leave GROQ_API_KEY empty for Gemini alone. Configuring Groq makes it primary with Gemini fallback and may send context to both. Keep STORE_TODAY fixed for fixtures. Live calls can cost money.
- Run `uv run --locked python -m copilot.config` to check the model and `uv run --locked python -m copilot.cli chat` for staff chat. Ask about QB-1001, review the SKU, reason and amount and reject uncertain refunds. Use `uv run --locked python -m copilot.cli logs` for counts.
- Configured help requires a dedicated 768-dimensional cosine index, PINECONE_API_KEY, PINECONE_INDEX and PINECONE_NAMESPACE. Check with `uv run --locked python -m copilot.config rag`. Set HELP_DIR to approved public Markdown only and CHUNK_OVERLAP to 1–799 characters. One writer runs `uv run --locked python -m copilot.cli rebuild-index` to embed and publish a version. Allow index consistency to settle. Leave MIN_SCORE blank until calibrated on authoritative data.
- Gemini embeds the question for ranked search. Only retrieval status enters model messages. Python filters untrusted chunks and renders citations or declines unsupported answers. Optional QB_LIVE_MODEL=1 changes demo model routing only. Demo help never uses Pinecone.

## Verification

~~~powershell
uv run --locked python -m pytest -q --basetemp="$env:TEMP/qb-$([guid]::NewGuid())"
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
~~~

Use a free port 5173. After building, run the optional integrated Chrome journey with `uv run --locked python -m tests.browser_demo`. Run these offline measurements in a disposable checkout because they overwrite snapshots.

~~~powershell
uv run --locked python -m evals.runner
uv run --locked python -m evals.agent
uv run --locked python -m evals.performance
~~~

The clean local run passed 352 Python and four mocked Chrome tests. Synthetic offline and saved live samples respectively achieved 25/25 and 3/3 agent tasks, 14/14 and 2/2 valid citations, and 8/10 and 2/2 exact supported answers. These samples cannot establish official E1–E3 compliance. Phase 1 live G11/G12 results remain pending. See [evaluation commands](evals/README.md) and [open decisions](docs/RELEASE.md#open-decisions).

## Repository map

`copilot/` contains the CLI, API, agents and domain services. `frontend/src/` holds the React app. `data/` contains fictional store inputs. `tests/` and `frontend/tests/` hold regressions. `evals/` contains cases, runners and snapshots. `specs/` and [WORKFLOW.md](WORKFLOW.md) trace decisions and verification.
