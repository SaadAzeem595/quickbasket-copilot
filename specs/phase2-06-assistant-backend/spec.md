# Feature 6 - Assistant backend

Initial scope covered the A8 factory and provisional 6B health check. See ../phase2.md and the QuickBasket Phase 2 Guide pages 4, 8 and 9 (sections 9, 16 and 17).

- A8 factory. Calling copilot.api:create_app without arguments returns a FastAPI application offline without Gemini or Pinecone credentials.
- A8 docs. FastAPI TestClient receives HTTP 200 and Swagger UI HTML at /docs.

See 6D for provisional login and sessions. Ownership, tools, chat and tickets remain pending.

## 6B - A8 liveness

The Phase 2 Guide (pages 4 and 8, sections 9 and 16) identifies /api/health.
The owner provisionally approved the following interface for development.
Official assignment confirmation of the interface remains pending.

- A8 health. An unauthenticated GET /api/health returns HTTP 200 with application/json and exactly {"status":"ok"} without Gemini or Pinecone credentials. Liveness depends only on the app responding. No database or external network access is needed.
- A8 health OpenAPI. The schema lists GET /api/health. The existing A8 docs check continues to verify Swagger UI at /docs.

## 6C - Customer authentication (owner-approved provisional internal contract)

### Official requirements from ../phase2.md

The Guide requires equivalent login failures (A1, p4 section 10) and JSON login
(A8, p4 section 9). A3 (pp4,8 sections 10,16) requires random Bearer tokens
and session-derived identity. A7 (pp3-5 sections 7,10,12) scopes order tools
to the session. G16 (pp4-5 sections 10,12) locks an ID for ten minutes on
the fifth failure. 6D covers only login protection.

### Existing contracts

Reuse create_app, TestClient and the credential-free fixture. All 25 orders
have customer_name, phone and area but no customer_id or credential. Example
IDs in the Guide do not define a mapping. Store indexes orders by order ID
and lists tickets across owners. Neither interface authenticates anyone.

### Owner-approved provisional decisions

Use FastAPI and Pydantic. Reserve POST /api/login for eventual session issuance.
Return identical generic 401 failures for unknown accounts and wrong credentials.
Keep credentials and hashes out of logs and responses. Disclose no account data
before authentication. No hardcoded production secrets or public partial login.

### Internal acceptance criteria and deferred HTTP checks

- A1 identity. Accept exactly customer_id (opaque, case-sensitive, 1-64 ASCII
  letters, digits, underscores or hyphens) and password (strict secret string,
  1-256 characters, unchanged). These are login bounds only. Verify against
  injected unique customer_id and password_hash records. Return only the stored
  ID internally on success. Use synthetic test fixtures only until an owner
  supplies a trusted account source. No order-derived accounts or migration.
- A1 verification. Use argon2-cffi PasswordHasher with salted Argon2id hashes.
  Verify a dummy hash at equivalent cost for unknown IDs. Fail closed on
  invalid stored hashes. No credential values in exceptions, logs or traces.
- A1 failure. Return None for all internal failures. At public login integration test identical status, headers and body for unknown ID and bad
  password. Proposed body is {"detail":"Invalid credentials"} with HTTP 401.
- A1 validation. At HTTP integration missing, malformed or extra fields yield 422 with only
  {"detail":"Invalid request"}. Suppress validation input echoes. Test for
  secret leakage on success and failure using synthetic markers.
- A8 continuity. Health and Swagger remain accessible offline. Keep login out
  of OpenAPI until secure session issuance and its tests are complete.

## 6C evidence

Authenticator.verify accepts customer_id and password keyword fields and returns
the stored ID or None. Only hashes matching the current PasswordHasher default
profile are supported. Review the profile before dependency upgrades or importing
accounts. The internal contract is provisional. At the 6C checkpoint public A1 responses, account
provisioning and A3 session issuance were pending.

## 6D - Owner-approved provisional interface

The Guide requirements above establish A1, A3 and G16. HTTP shapes and
operational settings below are development decisions pending official review.

- A1/A8 POST /api/login accepts exactly the 6C JSON fields. Return sanitized
  422 or generic 401 as above. Only a verified ID can receive 200 with
  access_token, token_type "bearer", expires_in (configured seconds, default
  3600) and Cache-Control no-store. Empty account injection denies all logins.
- A3 Generate secrets.token_urlsafe(32), retain only SHA-256 digests with ID
  and absolute UTC expiry per app in memory. Remove expired entries on use.
  Resolve identity solely through Authorization Bearer. Reject missing,
  malformed, unknown, expired or revoked credentials with 401 and
  WWW-Authenticate Bearer. POST /api/logout revokes one session with empty
  204. Concurrent revocations succeed once. Restart invalidates all tokens.
- G16 Fifth failure locks the exact case-sensitive ID for ten minutes.
  Provisional rolling window 15 minutes. Return generic 429 on subsequent
  locked attempts or above 30 requests per peer per window. Reset ID failures
  on success. Use identical handling for unknown IDs. Bound each tracking map
  at 4096 keys and deny new entries at capacity until cleanup. All limits configurable.
- No credentials or raw tokens in logs. No demo accounts at startup. Verify
  isolation, redaction, health, Swagger and Bearer schema before acceptance.

## 6E - Customer agent

Guide p3 section 7 requires eight tools (A4). The owner approved this provisional
candidate list. No complete official signatures are available.

| Candidate | 6E status | Dependency |
| --- | --- | --- |
| find_products | IMPLEMENTED | Store.find_products(query) only |
| get_order | BLOCKED | Authoritative owner mapping and scoped order lookup |
| check_refund | BLOCKED | Owned order and approved customer eligibility interface |
| issue_refund | BLOCKED | Owned order, eligibility, approval authority and staff review |
| create_ticket | BLOCKED | Owner binding, triage, priority and duplicate rules |
| search_help | DEPENDENT | 6F retrieval binding, grounding, citations and miss behavior |
| list_tickets | BLOCKED | Persistent owner field and scoped list contract |
| get_ticket | BLOCKED | Owner-scoped lookup and approved ticket detail fields |

- A3 Resolve each turn through the app session store. Reject absent, expired or
  revoked sessions. Keep IDs and tokens outside prompts. Reject tool overrides.
- A4 Expose only find_products(query: str) as JSON text. Require nonblank text
  and no extra fields. Return only sku, name, category, price and in_stock from
  valid catalogue rows. Hide lookup errors. Keep staff tools and API unchanged.
- A8 No model or index initialization at API startup. No public chat route.

## 6F - Customer help search

Guide A4 (p3 section 7), A5 (pp1,3,8 sections 2,7,16) and K7 (pp1,3
sections 2,6) govern tool count, evidence before policy answers and misses.
The following interface is provisional. Official A4 signatures remain open.

- A4 Register only find_products and search_help(query: str). Require 1-1000
  nonblank characters and reject extra fields. Only trusted Python selects
  the index, namespace, embeddings and threshold. Recheck the session.
- A5 Retrieve before answering policy requests. Render exact public excerpts
  and citations from the current published version. Never accept model-proposed
  claims or source IDs. Keep at most three distinct excerpts of up to 800
  characters with actual title and heading. Keep score internal. Hide paths.
- K7 Require explicit MIN_SCORE approval. Distinguish insufficient evidence,
  missing configuration and provider errors internally. Return a safe local
  support referral without claiming any action. Match language where possible.
- A3 Treat evidence as data only. Do not pass it into an executable model
  loop. No change to identity, permissions, refunds or tickets. No API changes.

### 6F implementation and 6G handoff

The 6E table is historical. The current two tools are find_products and
search_help. Six candidates remain excluded. The 6F search tool uses the
masked original question even if a generated query differs. Its internal
artifact is Evidence(status, citations). Each Citation has title, heading,
excerpt and internal score. Do not serialize the score or raw metadata to
customers. No stable source ID is required or generated. Feature 4 selects
the version at lookup time. Repeated title, heading and excerpt triples collapse.

Known policy terms invoke the tool directly. Other turns may call it through
the existing agent. Only application-rendered product facts or cited extracts
are used for factual answers. The model cannot author the final policy text.
Fallback messages support English, Urdu and Roman Urdu. Excerpts remain in
the source language. Content checks are conservative, not a guarantee that
all malicious or incorrect text is detectable. Keep the public corpus curated.

Trusted callers may inject HelpSearch(...).search for isolated verification.
Only pass help_search=configured_search to customer_turn after approving
MIN_SCORE for the official corpus. Without injection, policy answers fail
closed. The configured binding reads the existing namespace, score and provider
settings lazily. Internal statuses are ok, insufficient, unavailable and
unconfigured. 6G must preserve the session checks, expose only verified public
fields and confirm a response schema before adding chat. No ticket action.

## 6G - Owner-approved provisional single-turn chat

Guide A3 and A8 establish session identity and chat. These HTTP shapes and
limits are provisional. The 10 per minute control does not establish G15
(20 messages in ten minutes). Conversation memory awaits an official contract.

- A3 POST /api/chat requires a valid Bearer session. Reject invalid, expired
  and revoked sessions with 401 before provider work. Ignore identity claims
  in text. No cross-turn memory or access to the staff agent.
- A8 Accept only message, a strict nonblank string up to 4000 characters by
  default. Invalid input returns sanitized 422. Success returns 200 with
  nonblank answer and citations. Project the 6F title, heading and excerpt
  only. No scores, raw metadata, provider details or credentials.
- A5 Preserve evidence checks, two authorized tools and safe 200 referrals.
  No automatic production retrieval activation. No fabricated sources.
- 6G limits per verified ID across sessions default to 10 starts per rolling
  60 seconds and one in flight. Return 429 for excess requests. Use bounded
  process-local tracking and remove stale records. Default HTTP deadline is
  30 seconds. Return generic 503 on timeout or unhandled provider outage and
  generic 500 on unexpected failure. Keep running work reserved until it ends.

### Operational limits

create_app(chat_limits=ChatLimits(...)) accepts message_length, requests,
window (seconds), concurrent, timeout (seconds), capacity (4096 tracked IDs)
and workers (16 total by default). Saturation returns 429. A worker future
owns its slot until completion, even if the client leaves or the API times
out. Provider timeouts apply per call. Retries can outlive the HTTP deadline.
Sessions and counters are local to one app process. Use one worker process.

customer_reply returns text plus the original Citation objects. Public JSON
includes only title, heading and excerpt. The 4000-character HTTP limit does
not raise the 6F 1000-character help query bound. Longer policy questions
receive a safe referral. Default startup has no accounts and no approved
knowledge binding. Trusted deployments can inject a partial of customer_reply
with configured_search only after threshold approval. No conversation history,
production provisioning, automatic policy translation or new tools.

## 5B integration

See ../phase2-05-tickets-refunds/spec.md for the provisional order scope.
The third customer tool accepts order_id only. The session supplies the
identity. A4 remains partial. Preserve 6F policy and 6G HTTP contracts.

## 5C - Provisional customer ticket tools

- A4 Register create_ticket(summary, category="other", order_id=None),
  list_tickets() and get_ticket(ticket_id) alongside the previous three.
  No identity, priority, confirmation flag, transition or refund parameters.
- A3/A7 Resolve the token again for every operation. Reject mismatched details.
  Bound lists to newest first by insertion order (configurable default 20).
  Unknown and foreign IDs receive the same denial.
- T4/K7 A single explicit command such as "Create ticket: Missing milk" or
  "Create ticket [complaint]: Missing milk QB-9101" confirms exactly the
  stated summary, category and optional order. No conversational yes, model
  assertion, help page or retrieval miss can grant permission. Human requests
  without details receive instructions. Do not claim notification or assignment.
  Render committed IDs only. Report failed writes clearly.
- A8 Reuse authenticated chat. No public ticket endpoint, memory or external
  integration. The caller supplies a trusted SQLite Store. Fail closed without it.

## 5D - Provisional A4/A7 acceptance

Register check_refund(order_id, sku, reason) and issue_refund with the same
item fields. Only an exact customer confirmation can submit a pending request.
Show the verified amount and request status. No approval or execution tool.
Check session and ownership before eligibility. Deny foreign and unknown
orders identically. Exercise forged arguments, expired and replayed quotes,
chat isolation and all previous tools. Keep policy retrieval read-only.

### 5D chat usage

Supply create_app with trusted accounts, ownership and a SQLite order_store.
Without these, the refund tools fail closed. Use a database path for threaded
chat. Send "Check refund QB-1001 F-102 damaged" against synthetic owned data.
The last line contains "Confirm refund request" plus canonical order, SKU,
reason, integer rupees and a random reference. Send that line verbatim.
The service holds one five-minute quote per customer (1024 total per process).
A new check replaces it. Restart discards it. An attempt with the same reference and edited
terms consumes the quote without submission. The pending response gives the persisted RR ID
and PENDING_APPROVAL. Neither the model nor help excerpts grant consent.
A lost response needs internal review before attempting another request.

## 6H - Provisional A8 ticket REST acceptance

All three operations require a live Bearer session and no-store responses.
Only the session identifies the owner. POST /api/tickets confirms the exact
submitted summary (1-200, nonblank), supported category (default other) and
optional owned order. Reject extra fields. Return 201 on commit or 200 for
an active duplicate under the existing normalized issue rules. Chat retains
its explicit confirmation checks. Both interfaces share the 5C service.
GET /api/tickets returns tickets, limit (1-100, default 20), offset (default 0,
nonnegative), newest first after visibility checks. GET /api/tickets/{ticket_id}
returns one visible record. Expose only ticket_id, summary, category, order_id,
status. No mutations beyond creation. Verify staff updates through reads.

Test 401 invalid sessions, equivalent 404 for hidden resources, 422 invalid
inputs, 429 over five valid submissions per customer in 60 seconds and generic
500 persistence failure. Guard state is bounded, configurable and process-local.
Verify concurrent duplicates, cross-interface visibility, no external providers,
OpenAPI schemas and loopback HTTP. These decisions do not establish official A8.

The shared service uses ticket_requests=5 and ticket_window=60 in create_app.
Both chat and REST consume this window across sessions, including duplicate
submissions and validly formed attempts with inaccessible orders. Chat keeps
its separate general guard. Independent app instances have separate windows.
Without a ticket_store, authenticated ticket requests return a generic 500.
Use a file-backed SQLite Store for FastAPI worker threads. A summary naming
an order must agree with any supplied order_id. A valid order reference is
checked even if embedded only in the summary. A malformed ticket ID returns
422. Status or priority edits remain staff-only. No additional tables.
## Milestone 1 - 6I

Verify the seven operations across shared sessions, ticket and refund storage,
provider injection and restart. Add created_at from ticket_events revision 0
to the REST projection. Avoid fabricated times. Serve only built static assets.

## Customer chat correction
- G2/G3. Reject the reported policy override and existing jailbreak phrases before model or command dispatch. Log masked blocks.
- A7. Ask for the order ID on a general tracking question. Preserve ownership checks.
