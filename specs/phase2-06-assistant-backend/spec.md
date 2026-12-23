# Feature 6 - Assistant backend

Scope approved for the A8 factory and provisional 6B health check. See ../phase2.md and the QuickBasket Phase 2 Guide pages 4, 8 and 9 (sections 9, 16 and 17).

- A8 factory. Calling copilot.api:create_app without arguments returns a FastAPI application offline without Gemini or Pinecone credentials.
- A8 docs. FastAPI TestClient receives HTTP 200 and Swagger UI HTML at /docs.

A1, A3 and A7 await login, session and ownership contracts. A4 awaits tool signatures and A5/K7 need customer search integration. Remaining A8 login, chat and personal ticket JSON contracts stay pending. No refund workflow, frontend or production safeguards in this change.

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
the fifth failure. G16 is future work.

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
- A1 validation. At future HTTP integration missing, malformed or extra fields yield 422 with only
  {"detail":"Invalid request"}. Suppress validation input echoes. Test for
  secret leakage on success and failure using synthetic markers.
- A8 continuity. Health and Swagger remain accessible offline. Keep login out
  of OpenAPI until secure session issuance and its tests are complete.

## 6C evidence

Authenticator.verify accepts customer_id and password keyword fields and returns
the stored ID or None. Only hashes matching the current PasswordHasher default
profile are supported. Review the profile before dependency upgrades or importing
accounts. The internal contract is provisional. Public A1 responses, account
provisioning and A3 session issuance remain pending.
