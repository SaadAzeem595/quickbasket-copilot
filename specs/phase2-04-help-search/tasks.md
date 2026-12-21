# Verification checklist

- [x] K6/K7 Test source preservation, three-result cap, cutoff boundary and misses. Implement selection.
- [ ] K2 Test section metadata, overlap and length on synthetic Markdown.
- [x] K3 Test the embedding factory and missing-key handling offline.
- [ ] K3/K4 Verify settings, dimensions and storage modes without real network calls.
- [ ] K5 Verify repeat rebuilds and missing input protection.
- [ ] K6/K7 Connect search_help and verify retrieval against in-memory Qdrant.
- [ ] Confirm contract and corpus, run live checks, calibrate cutoff and review the diff.
