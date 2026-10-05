"""Execute the unchanged harness against Root's independently frozen authority."""
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-moving-ego-anchor-override3-preqa-anchor.json')
EXPECTED_ANCHOR = 'b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8'
EXPECTED = {
    'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': '9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c',
    'tests/test_meta_xr_simulator.py': '42ffe414eb601f2f455271f5a5cc50af33482a37474e09207fc2178f50185316',
    'tests/test_kit1103_migration.py': '434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621',
    'docs/XR_META_SIMULATOR.md': 'd9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c',
}
for path, expected in EXPECTED.items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, path
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate
target = OUT/'pre_qa_moving_anchor_1.json'
assert not target.exists(), 'Preserve prior gate result; use a new explicit receipt for a retry'
start = time.monotonic()
record = parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
result = run_pre_qa_gate(ROOT, record, approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED_ANCHOR)
result['execution'] = {'utc': datetime.now(timezone.utc).isoformat(), 'seconds': time.monotonic()-start,
                       'source_sha256': EXPECTED, 'actual_harness_execution': True}
target.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
print(json.dumps({'result':result['result'], 'obligations':len(result['evidence']),
                  'failed_required_ids':result['failed_required_ids'], 'receipt':str(target)}, indent=2))
raise SystemExit(0 if result['result']=='PRE_QA_READY' else 1)
