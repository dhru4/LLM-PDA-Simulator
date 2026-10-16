from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
root=Path.cwd();external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
preserve=external/'task35-restart-repair1-20261014-preservation.json'
assert hashlib.sha256(preserve.read_bytes()).hexdigest()=='927b25f19f345d6d9d7868c982477831dd5bff17ba5efd944c1097ff4c01dbf9'
protected=json.loads(preserve.read_text())['protected_files']
changed=[name for name,digest in protected.items() if not (root/name).is_file() or hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]
assert not changed,changed
result=run_pre_qa_gate(root,parse_pre_qa_manifest(root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'),approved_anchor=external/'task35-xr8-restart-repair3-20261014-anchor.json',expected_anchor_digest='d08945aeccfb479260c35bdb2ba754ad33b9f528bdeab350a914c74baaa715ea')
result['protected_file_count']=len(protected)
label=sys.argv[1];assert label.replace('_','').isalnum()
target=Path(__file__).resolve().parent/('pre_qa_repair3_'+label+'.json')
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(result=result['result'],failed_required_ids=result.get('failed_required_ids'),receipt=str(target),protected_files=len(protected))))
raise SystemExit(0 if result['result']=='PRE_QA_READY' else 1)
