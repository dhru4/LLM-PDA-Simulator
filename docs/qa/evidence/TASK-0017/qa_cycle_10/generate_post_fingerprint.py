"""Capture the cycle-9 post-runtime candidate fingerprint against cycle 4."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
EXPECTED = "8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d"
baseline = json.loads(
    (HERE.parent / "qa_cycle_4" / "candidate_fingerprint_after.json").read_text(
        encoding="utf-8-sig"
    )
)
files = []
changed = []
for item in baseline["files"]:
    path = ROOT / item["path"]
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    files.append({"path": item["path"], "sha256": actual})
    if actual != item["sha256"]:
        changed.append(
            {
                "path": item["path"],
                "expected_sha256": item["sha256"],
                "actual_sha256": actual,
            }
        )

exact = len(files) == 131 and not changed and baseline["aggregate_sha256"] == EXPECTED
result = {
    "schema": "llm_pda_qa_candidate_fingerprint_v1",
    "qa_cycle": 10,
    "phase": "after_runtime",
    "captured_utc": datetime.now(timezone.utc).isoformat(),
    "source_commit": "d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23",
    "aggregate_sha256": EXPECTED if exact else None,
    "file_count": len(files),
    "matches_before": exact,
    "before_aggregate_sha256": EXPECTED,
    "changed_files": changed,
    "files": files,
}
(HERE / "candidate_fingerprint_after.json").write_text(
    json.dumps(result, indent=2) + "\n", encoding="utf-8"
)
if not exact:
    raise SystemExit(f"Candidate fingerprint changed: {changed!r}")
print(f"PASS: post-runtime {len(files)} files exact; aggregate={EXPECTED}")
