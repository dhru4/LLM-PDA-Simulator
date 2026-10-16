from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
root=Path.cwd()
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-xr8-restart-baseline-20261014-anchor.json')
expected='5132b7eeb1a7ce4ffd66d1283c6cd0a81a8a714fe57321f71002095fed378e8e'
result=run_pre_qa_gate(root,parse_pre_qa_manifest(root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'),approved_anchor=anchor,expected_anchor_digest=expected)
label=sys.argv[1];assert label.replace('_','').isalnum()
target=Path(__file__).resolve().parent/('pre_qa_'+label+'.json')
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(result=result['result'],failed_required_ids=result.get('failed_required_ids'),receipt=str(target))))
raise SystemExit(0 if result['result']=='PRE_QA_READY' else 1)
