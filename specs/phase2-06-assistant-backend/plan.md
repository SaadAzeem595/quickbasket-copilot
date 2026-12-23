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
