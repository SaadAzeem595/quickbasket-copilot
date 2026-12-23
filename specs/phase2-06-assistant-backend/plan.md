# Implementation plan

Use uv to add FastAPI and Uvicorn and declare the existing HTTPX client for tests. Exercise the factory from a temporary directory with provider keys removed and dotenv disabled. Confirm failure before adding copilot/api.py. Return a fresh FastAPI instance with default documentation. Avoid importing agent or persistence code.

Run focused pytest checks and the full offline suite against the 228-test baseline. Launch locally with uv run uvicorn copilot.api:create_app --factory --reload and check /docs on port 8000.
