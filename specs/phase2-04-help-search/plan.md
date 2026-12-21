# Implementation plan

Start with the internal selection of scored LangChain Documents. Test ranking, source metadata and cutoff without credentials. Then add splitting, configure the existing Gemini integration and Qdrant, and connect the rebuild command and search_help. Use fake embeddings and in-memory storage for tests. Keep the Phase 1 policy and refund tools unchanged.

Do not invent a production cutoff. Compare E1 and E2 scores using the supplied help corpus and record the choice here before release.
