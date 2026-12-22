# Verification checklist

- [x] K6/K7 Test source preservation, three-result cap, cutoff boundary and misses. Implement selection.
- [x] K2 Test section metadata, overlap and length on synthetic Markdown.
- [x] K3 Test the embedding factory and missing-key handling offline.
- [x] K3/K4 Verify settings, dimensions and Pinecone index compatibility without real network calls.
- [x] K5 Verify repeat rebuilds and missing input protection.
- [x] P1-01 Verify exact overlap, metadata and full section reconstruction across realistic paragraphs.
- [x] P1-02 Verify interrupted first builds, upgrades, short batches, cleanup failures, restart and retry.
- [x] K6/K7 Connect search_help and verify retrieval against a simulated Pinecone index.
- [x] Verify live Gemini document and query dimensions.
- [x] Verify live Pinecone retrieval and cleanup in the designated namespace.
- [x] P1-03 Verify live ingestion, attribution and cleanup with temporary documents.
- [x] Record conditional technical acceptance PASS with 221 tests passed.
- [ ] P0-01 Confirm the official contract, corpus and instructor disposition of the Pinecone override. Verify the official rebuild.
- [ ] P0-02 E1 measure right-page retrieval on 20 questions. Inspect unsupported scores independently.
- [ ] P0-02 E2 verify 10 actual assistant handovers after T4/A5. Document calibration and keep 0.65 provisional until then.
- [ ] P1-04 Obtain Git integration approval. Official assignment acceptance remains BLOCKED.
- [ ] Student review of the final diff and independent checks.
