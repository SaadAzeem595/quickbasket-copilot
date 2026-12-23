# Implementation plan

Use uv to add FastAPI and Uvicorn and declare the existing HTTPX client for tests. Exercise the factory from a temporary directory with provider keys removed and dotenv disabled. Confirm failure before adding copilot/api.py. Return a fresh FastAPI instance with default documentation. Avoid importing agent or persistence code.

Run focused pytest checks and the full offline suite against the 228-test baseline. Launch locally with uv run uvicorn copilot.api:create_app --factory --reload and check /docs on port 8000.

## 6B - Provisional liveness check

Use the credential-free app fixture to test the response and OpenAPI operation before adding the route. Register one GET handler inside create_app. Run the focused tests and all 230 prior tests. Verify the live response, schema and Swagger on loopback.

Start from the application directory in PowerShell.

```powershell
Set-Location 'D:\SMIT-QuickBasket\SMIT-QuickBasket\quickbasket-copilot'
uv run uvicorn copilot.api:create_app --factory --reload
```

## 6C - Approved internal verifier

Use Pydantic strict validation and argon2-cffi defaults. Write failing
A1 tests using isolated synthetic records. Check duplicate IDs, malformed
hashes, identity integrity and redaction. Implement only an internal lookup
and verifier. Run focused tests and the full suite. Defer persistent storage
until provisioning and any migration are explicitly authorized.

## 6D handoff proposal only

Bind the verified ID to a fresh opaque 32-byte cryptographically random token.
Propose a server-side token digest and ID with a 30-minute absolute expiry,
revocation on logout and no refresh. Return HTTP 200 with only access_token,
token_type ("Bearer") and expires_in (1800 seconds), with Cache-Control no-store.
Approve lifecycle and storage before exposing login. Test expiry, revocation,
missing and forged tokens and generic login errors before release.

Resolve Authorization Bearer tokens server-side. Pass the resolved ID to order,
ticket and agent tool checks. Ignore identity claims from requests or model
text. Require explicit ownership records and deny access when absent. Treat
foreign and unknown orders alike. Never expose unfiltered list_tickets.
Future G16 should check lock state before verification, count failures per ID
atomically and preserve generic responses during lockout.
