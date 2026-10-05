"""Execute the unchanged harness with Root's independently supplied digest."""
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-desktop-routing-override4-preqa-anchor.json')
EXPECTED_ANCHOR = 'b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533'
EXPECTED = {
    'tools/launch_kit1103.py': 'edbf77ac80c6ad1f5dde727718d6bc511d2ab64cd43523d224407d02c6e1f9de',
    'tests/test_kit1103_migration.py': 'abda9a736e341238918e26fa4bf994658205f4fb70329cccd4da85c43694a902',
    'docs/XR_META_SIMULATOR.md': 'cebe0c3de5f91dfb68c8f92aa17ccdf56c7282da6689b9995c0003ae0e39b0fc',
}
for path, expected in EXPECTED.items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, path
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate
target = OUT/'pre_qa_desktop_routing_1.json'
assert not target.exists(), 'Never overwrite readiness evidence'
start = time.monotonic()
record = parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
result = run_pre_qa_gate(ROOT, record, approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED_ANCHOR)
result['execution'] = dict(utc=datetime.now(timezone.utc).isoformat(), seconds=time.monotonic()-start, source_sha256=EXPECTED, actual_harness_execution=True)
target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(result=result['result'],obligations=len(result['evidence']),failed_required_ids=result['failed_required_ids'],receipt=str(target)),indent=2))
raise SystemExit(0 if result['result']=='PRE_QA_READY' else 1)
