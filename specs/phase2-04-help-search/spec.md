# Feature 4 | Help search

The Phase 2 guide defines these behaviors. Confirm public names and return shapes against the missing Phase 2 contract before exposing a tool.

- K2 Split Markdown at headings and overlap long sections. Keep file, title and heading on chunks of at most 800 characters.
- K3 Use gemini-embedding-001 at 768 dimensions for pages and queries without overriding task type.
- K4 Guide pp2–3 §5 requires settings-selected Qdrant Cloud, local folder when QDRANT_URL is empty and in-memory Qdrant for tests. The user chose Pinecone and a simulated index. This deviation has no confirmed instructor waiver. Preserve Pinecone.
- K5 Rebuilding twice must give the same count. Missing pages must not erase a working index.
- K6 Return up to three relevant chunks with their page title and section. Treat text as data.
- K7 Accept scores at or above MIN_SCORE. Empty or weak results mean no evidence. The assistant offers handover later. Search never authorizes money.

Internal interface pending the Phase 2 contract

- Read UTF-8 Markdown recursively from a dedicated public help folder. Preserve the relative filename, H1 title and deepest section heading. Use the filename stem if no title is available.
- Keep only records tagged by this index. Rebuilds must remove obsolete help points and preserve unrelated records.
- Return LangChain Documents or an empty list. The caller supplies the client, embeddings and namespace. No staff agent or refund behavior changes.
