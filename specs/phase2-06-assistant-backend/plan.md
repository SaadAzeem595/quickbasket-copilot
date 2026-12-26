# Implementation plan

Use uv to add FastAPI and Uvicorn and declare the existing HTTPX client for tests. Exercise the factory from a temporary directory with provider keys removed and dotenv disabled. Confirm failure before adding copilot/api.py. Return a fresh FastAPI instance with default documentation. Avoid importing agent or persistence code.

Run focused pytest checks and the full offline suite against the 228-test baseline. Launch locally with uv run uvicorn copilot.api:create_app --factory --reload --no-proxy-headers and check /docs on port 8000.

## 6B - Provisional liveness check

Use the credential-free app fixture to test the response and OpenAPI operation before adding the route. Register one GET handler inside create_app. Run the focused tests and all 230 prior tests. Verify the live response, schema and Swagger on loopback.

Start from the application directory in PowerShell.

```powershell
Set-Location 'D:\SMIT-QuickBasket\SMIT-QuickBasket\quickbasket-copilot'
uv run uvicorn copilot.api:create_app --factory --reload --no-proxy-headers
```

## 6C - Approved internal verifier

Use Pydantic strict validation and argon2-cffi defaults. Write failing
A1 tests using isolated synthetic records. Check duplicate IDs, malformed
hashes, identity integrity and redaction. Implement only an internal lookup
and verifier. Run focused tests and the full suite. Defer persistent storage
until provisioning and any migration are explicitly authorized.

## 6D - Approved provisional sessions

Start with failing A1/A3/A8/G16 tests using injected synthetic accounts and a
UTC clock. Keep session mutation under a lock separate from login checks.
Serialize password attempts in a worker thread for atomic failure counting and
bounded Argon2 memory use. Check the peer limit before password work. Use the
6C credential model and verifier. Test concurrent revocation, time boundaries,
Swagger, live empty-source startup and the complete suite.

Run a single worker with --no-proxy-headers for direct connections. Use only
explicitly trusted proxies if forwarding is needed. Restart clears sessions
and limits. Serve over TLS outside local tests. Future tools must receive
the dependency's verified ID and require explicit ownership records.

Configure create_app(accounts=..., lifetime=..., limits=Limits(...)) in an
application factory. Lifetime, window and lockout are seconds. Inject trusted
CustomerAccount records only. No-argument startup uses an empty account set.
Synthetic records exist only in tests/test_sessions.py and tests/test_auth.py.
The per-peer dependency runs after JSON parsing. It limits credential attempts,
not traffic volume or malformed JSON parsing. Session cleanup is lazy on issue
and lookup. This single-process design serializes login verification.

## 6E - Single authenticated turn

Test with FakeChatModel before implementation. Resolve the session before model
construction. Bind only the product search callable. Use create_agent with a
separate prompt, PII redaction and bounded model calls. Avoid staff middleware
that writes tickets and avoid shared chat history. Run focused and full tests.

For 6F bind rag.search_help(query, client, embeddings, namespace, min_score)
with server-configured dependencies. Keep version and score filtering. Treat
documents as data, cite title and section, decline unsupported answers and
offer only available escalation. Confirm the public tool schema separately.

## 6F - Grounding

Start with fake Feature 4 providers and FakeChatModel. Bind search_help to
rag.search_help and keep the actual match score. Use a deterministic policy
path and a terminal tool result. Generate source labels in Python. Scope
clients to the search and keep server configuration out of the tool schema.
Verify low scores, unpublished hits, duplicates, unsafe content, errors and
credential-free startup. Run the full suite before isolated synthetic live
checks. Production needs official pages, calibration and E1/E2 data.
6G must preserve session binding and serialize only public citation fields.

## 6G - API boundary

Write failing TestClient checks using an injected clock and deterministic
agents. Extend the single-turn implementation to return original 6F citations
without parsing answer text. Preserve the existing string entry point.
Use the current_customer and bearer_token dependencies, a per-app chat guard
and off-loop execution. Tie release to actual worker completion. Validate
responses before serialization. Verify timeout with events, then regression
and loopback HTTP with isolated accounts. Keep production knowledge disabled.

### Manual authenticated loopback check with fake providers

From the project root in PowerShell, run this temporary, single-process test.
Use a disposable test password when prompted. Do not use a real credential.

```powershell
Set-Location 'D:\SMIT-QuickBasket\SMIT-QuickBasket\quickbasket-copilot'
$demo = @"
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory
from argon2 import PasswordHasher
import uvicorn
from copilot import rag
from copilot.api import create_app
from copilot.auth import CustomerAccount
from copilot.customer_agent import customer_reply
from copilot.help_search import HelpSearch
from tests.fakes import FakeChatModel
from tests.test_rag import FakeEmbedding, FakeIndex

account = CustomerAccount(customer_id='Synthetic', password_hash=PasswordHasher().hash(getpass('Temporary password: ')))
index, emb = FakeIndex(), FakeEmbedding(768)
with TemporaryDirectory() as folder:
    (Path(folder) / 'demo.md').write_text('# Fictional guide\n## Pickup\nFictional pickup policy uses gate 17.')
    rag.rebuild_index(index, emb, 'help', Path(folder), 40)
search = HelpSearch(index, emb, 'help', 0.9)

def demo(sessions, token, message):
    model = FakeChatModel(responses=[{'tool_call': {'name': 'find_products', 'args': {'query': 'F-101'}}}, 'done'])
    return customer_reply(sessions, token, message, model=model, help_search=search.search)

uvicorn.run(create_app(accounts=[account], chat_agent=demo), host='127.0.0.1', port=18007, proxy_headers=False, access_log=False)
"@
uv run --locked --offline --no-sync python -c $demo
```

1. Open http://127.0.0.1:18007/docs and check GET /api/health.
2. Execute POST /api/login with customer_id Synthetic and the temporary password.
3. Use Authorize with just the returned access_token. Keep it private.
4. POST /api/chat with {"message":"Find F-101"} for bananas and no citations.
5. Send {"message":"Fictional pickup policy uses gate 17."} exactly. The
   deterministic fake embedding matches that excerpt and returns one citation.
6. Send {"message":"Moon refund policy?"} for a support referral.
7. Execute POST /api/logout (204) and repeat chat with the revoked token (401).
8. Clear Swagger authorization, close the tab and stop Uvicorn with Ctrl+C.

## 5B integration

Inject validated order access into the existing customer agent. Bind the
tool per turn and check the session again before returning a terminal result.
Keep order information out of model-generated prose and shared memory.

## 5C plan

Use isolated chat tests before binding session-scoped tools. Match explicit
single-turn requests in Python, dispatch confirmed writes without model
rewriting and keep tool replies terminal. Verify fake attempts at escalation,
then all regressions and optional synthetic Gemini interaction.

## 5D plan

Bind session tools in the existing agent. Mirror explicit ticket dispatch for
writes. Issue one short-lived quote per customer with a fresh random reference.
Compare the entire confirmation in application code. Verify offline before
isolated Gemini checks. No public refund endpoints.

## 6H plan

Start with API tests. Share validated details and a transactional created flag
with chat. Apply pagination after ownership and order checks. Reuse the peer
limiter algorithm in a separate customer window. Use synchronous FastAPI
handlers for SQLite. Run focused, full and temporary loopback checks.

## 6I
Test the integrated demo and OpenAPI first. Verify isolated restart and the full regression suite.

## Customer chat correction
Test authenticated requests offline, then apply shared input checks and handle missing tracking IDs before dispatch.
