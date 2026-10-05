"""Update only unused QA admission code from Root-supplied literals. No QA run."""
import ast,difflib,hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent/'saved_migration_cases_1'
path=HERE/'run_saved_cases.py';old=path.read_text(encoding='utf-8')
backup=HERE/'admission_predecessor_1';backup.mkdir(exist_ok=False)
for name in ('run_saved_cases.py','prepared_checkpoint.json'):
    shutil.copyfile(HERE/name,backup/name)
new=old.replace("    raise RuntimeError('PREPARATION_ONLY: successor Root readiness, trusted digest and exact candidate pins not yet supplied; no native dispatch')\n",'')
new=new.replace('b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8','b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533')
new=new.replace('tier1_moving_anchor_summary.json','tier1_desktop_routing_summary.json')
new=new.replace('gate_required_count\']==161','gate_required_count\']==168').replace("len(root_gate['evidence'])==161","len(root_gate['evidence'])==168")
new=new.replace('Root161 receipt','Root168 receipt')
new=new.replace('xr-task-03-moving-ego-anchor-override3-preqa-anchor.json','xr-task-03-desktop-routing-override4-preqa-anchor.json')
new=new.replace('orchestrator/moving_anchor_authority.json','orchestrator/desktop_routing_authority.json')
new=new.replace('e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0','9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2')
for before,after in (
 ('c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb','edbf77ac80c6ad1f5dde727718d6bc511d2ab64cd43523d224407d02c6e1f9de'),
 ('434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621','abda9a736e341238918e26fa4bf994658205f4fb70329cccd4da85c43694a902'),
 ('d9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c','cebe0c3de5f91dfb68c8f92aa17ccdf56c7282da6689b9995c0003ae0e39b0fc')):
    new=new.replace(before,after)
new=new.replace("    assert root_gate['approved_anchor_digest']==expected_digest", "    assert root_gate['approved_anchor_digest']==expected_digest\n    assert root_gate['candidate_obligation_digest']=='d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47'\n    assert root_gate['execution']['exit_code']==0\n    expected_root_gate=HERE.parent.parent/'orchestrator/pre_qa_desktop_routing_1.json'\n    assert root_gate_path.resolve()==expected_root_gate.resolve()")
new=new.replace("    assert anchor_digest==expected_digest", "    assert anchor_digest==expected_digest\n    approval_tuple={'task_id':'TASK-0028','task_revision':'xr-task-03-desktop-routing-override4','trust_design_revision':'xr-task-03-desktop-routing-override4','source_commit':'663bc46017d6ddff83acb283a8615e2e9c90b546','researcher_approval_reference':'2026-10-04-researcher-approved-xr-task3-extra-cycle-4'}\n    approved=json.loads(anchor.read_text(encoding='utf-8-sig'))\n    assert {key:approved[key] for key in approval_tuple}==approval_tuple\n    assert hashlib.sha256(json.dumps(approved['obligations'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()=='d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47'")
new=new.replace('actual Root161 readiness','actual Root168 desktop-routing readiness')
ast.parse(new);path.write_text(new,encoding='utf-8')
(HERE/'admission_successor.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved_extra4_preparation',tofile='Root168_admission_successor')),encoding='utf-8')
record=json.loads((backup/'prepared_checkpoint.json').read_text())
record['files']['run_saved_cases.py']=hashlib.sha256(path.read_bytes()).hexdigest()
record['state']='PREPARED_ROOT168_ADMISSION; actual READY/independent affected QA receipt/Root native dispatch REQUIRED; not executed'
record['successor_root_authority']={'trusted_canonical':'b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533','authority_raw':'9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2','obligation_digest':'d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47','required_count':168,'receipt':'owner_override_4_20261004/orchestrator/pre_qa_desktop_routing_1.json','status':'ACTUAL_RESULT_AND_DISPATCH_PENDING; no candidate readiness claimed'}
(HERE/'prepared_checkpoint.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps({'wrapper_sha256':record['files']['run_saved_cases.py'],'probe_unchanged':record['files']['saved_cases_probe.py'],'core_unchanged':record['files']['saved_case_semantics.py'],'state':record['state']}))
