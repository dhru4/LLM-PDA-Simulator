from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path.cwd()))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate

root = Path.cwd()
manifest = root / 'docs/tasks/active/TASK-0034-xr-task-08-dynamic-lan.md'
anchor = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task34-xr8-lan-preqa-anchor.json')
# Independently held Orchestrator digest, never obtained from candidate contents.
expected = 'bd5ff79f7ba66072f4b176efcaf6bc39a7d916bd69a33769a232d7b66dc0eef4'
result = run_pre_qa_gate(root, parse_pre_qa_manifest(manifest), approved_anchor=anchor, expected_anchor_digest=expected)
label = sys.argv[1]
assert label.replace('_', '').isalnum()
out = root / f'docs/qa/evidence/TASK-0034/orchestrator/pre_qa_{label}.json'
with out.open('x', encoding='utf-8') as stream:
    stream.write(json.dumps(result, indent=2) + '\n')
print(json.dumps(dict(result=result['result'], failed_required_ids=result.get('failed_required_ids'), evidence_path=str(out))))
raise SystemExit(0 if result['result'] == 'PRE_QA_READY' else 1)
