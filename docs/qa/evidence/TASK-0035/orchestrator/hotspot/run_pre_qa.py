from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
root=Path.cwd()
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-xr8-hotspot-preqa-anchor.json')
# Independently held approval digest, never sourced from candidate contents.
expected='fc077647bd4fa3dbc7cfbf79756350541e07679a761e0427e6ec1eba1406158a'
result=run_pre_qa_gate(root,parse_pre_qa_manifest(manifest),approved_anchor=anchor,expected_anchor_digest=expected)
label=sys.argv[1]
assert label.replace('_','').isalnum()
out=root/f'docs/qa/evidence/TASK-0035/orchestrator/hotspot/pre_qa_{label}.json'
with out.open('x',encoding='utf-8') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(result=result['result'],failed_required_ids=result.get('failed_required_ids'),evidence_path=str(out))))
raise SystemExit(0 if result['result']=='PRE_QA_READY' else 1)
