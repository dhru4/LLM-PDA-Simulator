import ast,hashlib,json,subprocess,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(OUT))
from watcher_contract import post_ready_sample
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
EXT=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
p=EXT/'task35-restart-repair1-20261014-preservation.json';assert hashlib.sha256(p.read_bytes()).hexdigest()=='927b25f19f345d6d9d7868c982477831dd5bff17ba5efd944c1097ff4c01dbf9'
b=json.loads(p.read_text(encoding='utf8'));changed=[n for n,h in b['protected_files'].items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h];assert not changed
source=json.loads((ROOT/'docs/qa/evidence/TASK-0035/implementation/restart_repair1_20261014/source-receipt.json').read_text(encoding='utf8'))
for row in source['files']:assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
a=json.loads((OUT/'admission.json').read_text());assert len(a['commands'])==4 and all(c['exit_code']==0 for c in a['commands'])
for row in a['commands']:assert hashlib.sha256((OUT.parent/(row['check']+'.log')).read_bytes()).hexdigest()==row['log_sha256']
g=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'),approved_anchor=EXT/'task35-xr8-restart-repair3-20261014-anchor.json',expected_anchor_digest='d08945aeccfb479260c35bdb2ba754ad33b9f528bdeab350a914c74baaa715ea');assert g['result']=='PRE_QA_READY'
(OUT/'pre_qa_independent.json').write_text(json.dumps(g,indent=2)+'\n',encoding='utf8')
cases=[]
for label,sample,expected in [('cached_before_GUI',{'at':99,'status':{'observed_at':99,'valid':True}},False),('fresh_observer_old_status',{'at':101,'status':{'observed_at':99,'valid':True}},False),('invalid_after_GUI',{'at':101,'status':{'observed_at':101,'valid':False}},False),('post_GUI_and_status',{'at':101,'status':{'observed_at':100.5,'valid':True}},True)]:
 assert post_ready_sample(sample,100)==expected;cases.append({'case':label,'passed':True})
for p in OUT.glob('*.py'):ast.parse(p.read_text(encoding='utf8'))
(OUT/'resume_admission.json').write_text(json.dumps({'passed':True,'protected_files':len(b['protected_files']),'changed':changed,'candidate_sources_unchanged':True,'prior645_and_four_commands':'PASS_REUSED exact initial cycle receipt/log hashes','fresh_gate':'106 PRE_QA_READY','readiness_synchronization_cases':cases,'actual_repair_counter':'3/3','initial_attempt_classification':'TEST_ERROR'},indent=2)+'\n',encoding='utf8')
print('Resume admission/106/source/preservation PASS; initial645+four commands valid PASS_REUSED; post-ready synchronization happy and3negatives PASS')
