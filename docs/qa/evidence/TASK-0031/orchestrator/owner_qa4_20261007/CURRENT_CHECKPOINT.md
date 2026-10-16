# Current Task6 checkpoint — QA4 PASS

Start with the adjacent LATEST_QA_CHECKPOINT.json and final_verification.json. This supersedes the *current disposition* of the old QA3 stop pointer without changing that pointer or any old evidence. Manual acceptance remains pending; do not merge.

1. Verify the literal held hashes, all21 source bytes, all1291 historical files, external approved anchor and final checkpoint/reference/helper/evidence files before any reuse. `verify_final.py` is a read-only verifier; it never runs QA. Its existing output must not be overwritten; an authorized future verifier may emit a new dated record.
2. Use the existing harness impact/dependency/checkpoint APIs. Only eligible unchanged completed results may become PASS_REUSED. QA4 has2 fresh phases and7 reused phases; previous FAIL and NOT_EXECUTED entries remain historical, not silently relabeled.
3. Preserve raw unequal-profile facts. The exact shader_count compatibility decision is QA4-only, subject to all documented guards; it is not a future automatic exemption. Missing provenance, changed source/runtime/helpers/settings or obligations invalidates affected reuse. Never backfill runtime facts.
4. Full raw .log files and scientific CSV/events remain local at the original evidence paths and are not included in the safe Git package. Preserve them. A checkout lacking a referenced raw file cannot reuse that check merely from its saved hash: restore the exact retained artifact or mark the evidence unavailable.
5. No new QA/repair cycle or task is authorized by this checkpoint. User direction is required for new work. The original3 automatic cycles plus1 explicit owner cycle are exhausted.
