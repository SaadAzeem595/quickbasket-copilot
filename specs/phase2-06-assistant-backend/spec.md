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
