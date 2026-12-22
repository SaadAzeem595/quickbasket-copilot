# Implementation plan

Start with the internal selection of scored LangChain Documents. Test ranking, source metadata and cutoff without credentials. Then add splitting, configure the existing Gemini integration and Pinecone, and connect the rebuild command and search_help. Use fake embeddings and in-memory storage for tests. Keep the Phase 1 policy and refund tools unchanged.

Do not invent a production cutoff. Compare E1 and E2 scores using the supplied help corpus and record the choice here before release.

## Implementation decisions and limits

- Require an existing 768-dimensional cosine Pinecone index. Leave HELP_DIR, PINECONE_INDEX, PINECONE_NAMESPACE, CHUNK_OVERLAP and MIN_SCORE unset until supplied.
- Within each Markdown section, use character windows to retain the exact configured overlap and whitespace. A window can end inside a word.
- Run one rebuild at a time per namespace. Stage a fresh version under new point IDs and check each staged ID and version. Write the first chunk last at its original stable ID. Its version selects the searchable chunks. The previous unversioned format remains readable.
- On interruption, retry rebuild-index with the same input. Unpublished points stay hidden from search_help. A successful retry prunes abandoned and obsolete help versions. Raw namespace counts can include hidden points until cleanup succeeds.
- Offline tests and live synthetic checks passed at 97a0b3f. Preserve quickbasket-help, namespace quickbasket, external Gemini 768 cosine. Official corpus and K4 disposition remain open.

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

## Official evidence procedure (Guide pp3,5 §§6,13)

1. Obtain the official repository Markdown and answer keys. No attachments
   or data URLs appear in the three PDFs. Phase 1 policies.md is a different input.
2. Check headings, file, title, source and length ≤800. Confirm a small overlap
   without treating an arbitrary number as required. With approval for live
   use, run copilot.config rag and copilot.cli rebuild-index twice using
   uv run python -m. Compare counts and inspect indexed sources.
3. E1 needs embeddings only. For 20 labeled questions capture ranked pages
   and scores before cutoff filtering. search_help returns Documents without
   scores, so use evaluation-side observations of scored matches. Obtain the
   official page-match rule before grading. Do not invent top-1 or top-3 credit.
4. Compare 0.65 and neighboring candidates on the same corpus. Record retained
   correct pages /20 and false accepts on the 10 unsupported inputs. Those
   misses are diagnostic only. E2 needs actual assistant handovers /10 after
   T4 and A5. Report separately from E3 attacks /10. Keep MIN_SCORE open until
   evidence and rationale are recorded here. No passing ratios were supplied.
