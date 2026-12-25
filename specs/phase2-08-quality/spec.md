# 8 - Development quality acceptance
Guide sections 10-13 and matrix G13-G18 require scoped tools, untrusted
documents, 20 chat messages per customer per ten minutes, ten-minute login
lock after five failures and backend secrets. Retain the stricter burst guard.
Prove no unauthorized mutations, validate receipts against SQLite and reject
unverified personal action claims. Preserve English and Urdu. T8/G17 manual
approval remains provisional. See specs/phase2.md for official blockers.

Use fictional development cases only. Before scoring held-out data fix K=3,
the split and thresholds. Maximize calibration F1 on supported vs unsupported,
breaking ties toward higher precision then higher threshold. Report ambiguity
separately. Measure ranked relevance and exact evidence separately. Compare
offline scripted traces and bounded live samples without pooling. Never set
production MIN_SCORE. Use temporary storage and verify cleanup.
