# Implementation plan

Start with the internal selection of scored LangChain Documents. Test ranking, source metadata and cutoff without credentials. Then add splitting, configure the existing Gemini integration and Pinecone, and connect the rebuild command and search_help. Use fake embeddings and in-memory storage for tests. Keep the Phase 1 policy and refund tools unchanged.

Do not invent a production cutoff. Compare E1 and E2 scores using the supplied help corpus and record the choice here before release.

Implementation decisions pending official confirmation

- Require an existing 768-dimensional cosine Pinecone index. Leave HELP_DIR, PINECONE_INDEX, PINECONE_NAMESPACE, CHUNK_OVERLAP and MIN_SCORE unset until supplied.
- Within each Markdown section, use character windows to retain the exact configured overlap and whitespace. A window can end inside a word.
- Run one rebuild at a time per namespace. Stage a fresh version under new point IDs and check each staged ID and version. Write the first chunk last at its original stable ID. Its version selects the searchable chunks. The previous unversioned format remains readable.
- On interruption, retry rebuild-index with the same input. Unpublished points stay hidden from search_help. A successful retry prunes abandoned and obsolete help versions. Raw namespace counts can include hidden points until cleanup succeeds.
- Verify offline with deterministic embeddings. Check live Gemini separately with synthetic text. Cloud and official data checks remain open.

### Provisional live cutoff comparison

On three temporary pages, accept the highest cosine score when it meets the
cutoff. Count correct top pages retained, unsupported questions rejected and
ambiguous questions accepted separately. See WORKFLOW.md for the observations.

| Cutoff | Correct retained | Unsupported rejected | Ambiguous accepted |
| --- | --- | --- | --- |
| 0.60 | 4/4 | 2/4 | 1/2 |
| 0.65 | 4/4 | 4/4 | 1/2 |
| 0.70 | 3/4 | 4/4 | 0/2 |
| 0.75 | 1/4 | 4/4 | 0/2 |

Do not set MIN_SCORE from this smoke test. There is no held-out official
sample, and the scores depend on the available pages. E2 handover was not tested.
