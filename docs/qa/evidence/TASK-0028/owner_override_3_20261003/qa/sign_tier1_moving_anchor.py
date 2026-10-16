"""Independent read-only readiness/affected-QA receipt; no gate or native launch."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path('D:/ov/LLM-PDA-Simulator')
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record
EXPECTED='b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8'
TUPLE={'task_id':'TASK-0028','task_revision':'xr-task-03-moving-ego-anchor-override3',
    'trust_design_revision':'xr-task-03-moving-ego-anchor-override3',
    'source_commit':'663bc46017d6ddff83acb283a8615e2e9c90b546',
    'researcher_approval_reference':'2026-10-03-researcher-approved-xr-task3-extra-cycle-3'}
anchor_path=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-moving-ego-anchor-override3-preqa-anchor.json')
anchor=json.loads(anchor_path.read_text(encoding='utf-8-sig'))
canonical=lambda value:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest()
assert canonical(anchor)==EXPECTED and {k:anchor[k] for k in TUPLE}==TUPLE
gate_path=BASE.parent/'orchestrator/pre_qa_moving_anchor_1.json'
gate=json.loads(gate_path.read_text(encoding='utf-8-sig'))
assert gate['result']=='PRE_QA_READY' and gate['approved_anchor_digest']==EXPECTED and gate['approval_tuple']==TUPLE
assert len(gate['evidence'])==161 and not gate['failed_required_ids'] and all(row['passed'] for row in gate['evidence'] if row['required'])
record=parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
assert not validate_pre_qa_record(record)
assert record['obligations']==anchor['obligations'] and len(record['obligations'])==161
assert pre_qa_obligation_digest(record)==gate['candidate_obligation_digest']
assert [r['requirement_id'] for r in record['obligations']]==[r['requirement_id'] for r in gate['evidence']]
old_anchor_path=anchor_path.with_name('xr-task-03-scale-override2-preqa-anchor.json')
old_anchor=json.loads(old_anchor_path.read_text(encoding='utf-8-sig'))
assert canonical(old_anchor)=='91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5'
assert anchor['obligations'][:154]==old_anchor['obligations']
cp=json.loads((BASE/'moving_ego_acceptance_4/preparation_checkpoint.json').read_text(encoding='utf-8'))
authority=BASE.parent/'orchestrator/moving_anchor_authority.json'
assert hashlib.sha256(authority.read_bytes()).hexdigest()=='e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0'
source_rows=[{'path':path,'expected':expected,'actual':hashlib.sha256((ROOT/path).read_bytes()).hexdigest()} for path,expected in cp['expected_sources'].items()]
assert len(source_rows)==9 and all(r['expected']==r['actual'] for r in source_rows)
for row in cp['files']:assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
branch=subprocess.run(['git','branch','--show-current'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip()
head=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip()
assert branch=='codex/xr-task-03-meta-xr-simulator' and head==TUPLE['source_commit']
tests=[]
for name,count in (('meta_tests',17),('migration_tests',13)):
    path=BASE/'offline_moving_anchor_1'/f'{name}.log'
    text=path.read_text(encoding='utf-8-sig',errors='replace')
    assert re.search(rf'Ran {count} tests in ',text) and re.search(r'^OK\s*$',text,re.M) and 'FAILED (' not in text
    tests.append({'name':name,'test_count':count,'exit_code':0,'exit_code_provenance':'Independent tools.exec_command/write_stdin completion exit0',
        'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
validators=[]
for name in ('applications','project'):
    path=BASE/'offline_moving_anchor_1'/f'{name}.log'
    text=path.read_text(encoding='utf-8-sig',errors='replace')
    assert text.strip()
    validators.append({'name':name,'exit_code':0,'exit_code_provenance':'Independent tools.exec_command completion exit0',
        'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
prior_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa/tier1_scale_override2_summary.json'
prior=json.loads(prior_path.read_text(encoding='utf-8'))
assert prior['status']=='PASS' and prior['gate_required_count']==154
result={'status':'PASS','scope':'Independent affected offline QA only; full Task3/native acceptance not issued',
    'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),
    'gate_result':gate['result'],'gate_required_count':161,'expected_anchor_digest':EXPECTED,
    'root_gate_path':str(gate_path),'root_gate_sha256':hashlib.sha256(gate_path.read_bytes()).hexdigest(),
    'independent_anchor_tuple':TUPLE,'candidate_obligation_digest':pre_qa_obligation_digest(record),
    'old154_obligation_objects_unchanged':True,'fresh_seven_additive_obligations':7,
    'source_checkpoint_matches':True,'source_rows':source_rows,'branch':branch,'head':head,
    'affected_tests':tests,'validators':validators,'affected_test_count':30,
    'prior_reuse':{'path':str(prior_path),'sha256':hashlib.sha256(prior_path.read_bytes()).hexdigest(),
        'valid_unaffected':'Prior full384 PASS supplies unaffected module checks, USD validation, deterministic baseline build and eight dryruns; runtime/dependency/launcher/scientific files unchanged. Affected Meta/migration module results superseded by fresh30; no current full-suite replay claimed.',
        'invalidated':'Old adapter native carry and old live pin/readback expectations are not current PASS. Fresh candidate-only carry/source/cleanup/reconnect still required.',
        'not_executed':'Remaining applicable migration functional cases/current final desktop; no broader provider campaigns.'},
    'native':'NOT_EXECUTED_HOLD_ROOT_FINAL_GO','manual_input':'NOT_AUTHORIZED'}
(BASE/'tier1_moving_anchor_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'status':result['status'],'gate':161,'tests':30,'validators':2,'nine_source_match':True,'old154_preserved':True,'native':result['native']}))
