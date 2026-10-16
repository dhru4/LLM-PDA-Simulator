"""Root read-only candidate gate; external anchor authority supplied as literal."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

ANCHOR = Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task31-xr6-preqa-anchor.json")
EXPECTED = "2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f"
manifest = ROOT / "docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md"
output = Path(sys.argv[1]).resolve()
assert output.is_relative_to(Path(__file__).resolve().parent) and not output.exists()
result = q.run_pre_qa_gate(ROOT, q.parse_pre_qa_manifest(manifest), approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED)
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(dict(result=result["result"], failed_required_ids=result.get("failed_required_ids"), obligation_count=len(result.get("evidence", [])), output=str(output))))
raise SystemExit(0 if result["result"] == "PRE_QA_READY" else 1)
