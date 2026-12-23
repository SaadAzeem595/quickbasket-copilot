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
