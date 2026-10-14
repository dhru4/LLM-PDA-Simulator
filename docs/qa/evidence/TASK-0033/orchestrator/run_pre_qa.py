from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate

root=Path.cwd()
manifest=root/'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task33-xr8-preqa-anchor.json')
# Independent Orchestrator-held expected canonical digest, never loaded from candidate.
expected='ebc49a3cc74424446941acc7d8cc945da83fa484a1d4ecc99a79e5636552bcde'
result=run_pre_qa_gate(root,parse_pre_qa_manifest(manifest),approved_anchor=anchor,expected_anchor_digest=expected)
label=sys.argv[1] if len(sys.argv)>1 else 'initial'
assert label.replace('_','').isalnum()
out=root/f'docs/qa/evidence/TASK-0033/orchestrator/pre_qa_{label}.json'
with out.open('x') as stream:
    stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({'result':result['result'],'failed_required_ids':result.get('failed_required_ids'), 'evidence_path':str(out)}))
raise SystemExit(0 if result['result']=='PRE_QA_READY' else 1)
