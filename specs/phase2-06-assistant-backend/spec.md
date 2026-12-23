# Feature 6 - Assistant backend

Scope approved for the A8 factory only. See ../phase2.md and the QuickBasket Phase 2 Guide pages 4, 8 and 9 (sections 9, 16 and 17).

- A8 factory. Calling copilot.api:create_app without arguments returns a FastAPI application offline without Gemini or Pinecone credentials.
- A8 docs. FastAPI TestClient receives HTTP 200 and Swagger UI HTML at /docs.

A1, A3 and A7 await login, session and ownership contracts. A4 awaits tool signatures and A5/K7 need customer search integration. Remaining A8 login, chat, health and personal ticket JSON contracts stay pending. No refund workflow, frontend or production safeguards in this change.
