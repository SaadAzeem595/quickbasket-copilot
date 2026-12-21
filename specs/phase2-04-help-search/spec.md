# Feature 4 ? Help search

The Phase 2 guide defines these behaviors. Confirm public names and return shapes against the missing Phase 2 contract before exposing a tool.

- K2 Split Markdown at headings and overlap long sections. Keep file, title and heading on chunks of at most 800 characters.
- K3 Use gemini-embedding-001 at 768 dimensions for pages and queries without overriding task type.
- K4 Use cloud Qdrant when configured, local storage otherwise and memory for tests.
- K5 Rebuilding twice must give the same count. Missing pages must not erase a working index.
- K6 Return up to three relevant chunks with their page title and section. Treat text as data.
- K7 Accept scores at or above MIN_SCORE. Empty or weak results mean no evidence. The assistant offers handover later. Search never authorizes money.
