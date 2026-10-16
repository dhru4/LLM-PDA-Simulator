"""File-only assembly/compile of reviewed QA successor; never launches Kit/tests."""
import ast
import copy
import difflib
import hashlib
import json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
PREV=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/qa/saved_migration_cases_2'
OUT=Path(__file__).parent/'early_tor_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v):(OUT/n).write_text(json.dumps(v,indent=2),encoding='utf-8')
helpers=['carry_controls_readonly.py','callback_snapshot.py','graph_readonly.py','public_exclusive_binding_r2.py','public_binding_receipt.json','owner_process_path.py']
for name in helpers:
    target=OUT/name
    if target.exists():assert target.read_bytes()==(PREV/name).read_bytes()
    else:target.write_bytes((PREV/name).read_bytes())
raw=(ROOT/'scenarios/ego_automation_test.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='bc06977f2f2dcff1609f5a0fb318484f0161fa0aad4e07b80bce97de404f1af8'
base=json.loads(raw);fixture=copy.deepcopy(base)
fixture['scenario_name']='TASK0028_QA_DIAGNOSTIC_EARLY_TOR_3S'
fixture['events']=[{'id':'diagnostic_early_tor','enabled':True,'trigger':{'type':'time','value':3.0},'action':{'type':'tor','release_automation':True}},{'id':'diagnostic_end','enabled':True,'trigger':{'type':'after_event','event_id':'diagnostic_early_tor','value':8.0},'action':{'type':'end_trial','stop_timeline':True}}]
assert {k:v for k,v in fixture.items() if k not in ('scenario_name','events')}=={k:v for k,v in base.items() if k not in ('scenario_name','events')}
assert 'events' not in base
put('early_tor_fixture.json',fixture)
condition_hashes={'conditions/fixed_visual_only.json':'6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94','conditions/fixed_audio_only.json':'e4437f83d306eb88d5828070f41462e19e340cd42303caf45ede60717321bce1','conditions/fixed_visual_audio.json':'963a8da7eeca03552bc43e226a00e6a50dec8bc58143f269531266168174c428','conditions/no_warning_control.json':'69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089'}
assert all(sha(ROOT/p)==h for p,h in condition_hashes.items())
put('early_tor_fixture_receipt.json',{'status':'PREPARATION_ONLY_ROOT_AUTHORITY_REQUIRED','source_scenario_sha256':hashlib.sha256(raw).hexdigest(),'input_hashes':dict(condition_hashes,**{'early_tor_fixture.json':sha(OUT/'early_tor_fixture.json')}),'diagnostic_only':True,'case_indices':[0,1,2,3],'bounds':{'per_trial_sim':20,'per_trial_wall':120,'native_total_wall':300,'post_quit_owned_absence':30},'public_controls':['prepare_trial','prepare_warning','run','reset_trial','abort_trial'],'public_reads':['status','trial_status','preparation_status','warning_preparation_sources']})

old=(PREV/'saved_cases_probe.py').read_text(encoding='utf-8');new=old.replace('Exact admitted saved-case desktop baseline. No XR/input/source setters.','Owner-authorized early TOR/HMI desktop diagnostic only. No XR/input/source setters.').replace('from saved_case_semantics import CASES,run_case','from early_tor_semantics import CASES,run_case').replace("'saved_fixture_receipt.json'","'early_tor_fixture_receipt.json'").replace('fixture_start=time.monotonic()','fixture_start=native_start').replace('>=3000','>=300').replace("'fixture_native3000'","'fixture_native300'")
new=new.replace('async def run():\n','async def run():\n    native_start=time.monotonic()\n')
capture_admission="""        capture_id=manager.get_enabled_extension_id('omni.kit.renderer.capture')
        check('pinned_capture_already_enabled',capture_id=='omni.kit.renderer.capture-2.0.1',capture_id)
        capture_path=manager.get_extension_path(capture_id)
        check('pinned_capture_package_path',Path(capture_path).name=='omni.kit.renderer.capture-2.0.1+00c488ae.wx64.r.cp312',capture_path)
        write('capture_enabled_identity.json',{'enabled_id':capture_id,'path':capture_path,'public_dict':plain(manager.get_extension_dict(capture_id)),'no_enable_or_install':True})
"""
new=new.replace('        # Exclusive public baseline control recipe, no UI/service duplication.\n',capture_admission+'        # Exclusive public baseline control recipe, no UI/service duplication.\n')
start=new.index('        async def desktop_capture():');end=new.index("        STATE['completed_cases']=[]",start)
new=new[:start]+new[end:]
prior_call="row=await run_case(binding,index,ROOT,OUT,RUN,fixture['input_hashes'],APP,timeline,emit,check,source_capture,world,normalize_condition,normalize_scenario,first_boundary if index==0 else None,desktop_capture if index==case_indices[0] else None)"
new_call="row=await asyncio.wait_for(run_case(binding,index,ROOT,OUT,RUN,fixture['input_hashes'],APP,timeline,emit,check,source_capture,world,normalize_condition,normalize_scenario,first_boundary,None),timeout=max(.01,300-(time.monotonic()-native_start)))"
assert prior_call in new;new=new.replace(prior_call,new_call).replace('TASK0028_SAVED_CASE_COLLECTED','TASK0028_EARLY_TOR_COLLECTED').replace('SAVED_CASES_COLLECTED_PENDING_VALUE_LOG_NATIVE_PROCESS_REVIEW','EARLY_TOR_COLLECTED_PENDING_PIXELS_VALUE_LOG_NATIVE_PROCESS_REVIEW')
(OUT/'early_tor_probe.py').write_text(new,encoding='utf-8')
(OUT/'early_tor_probe.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='used_saved_cases_2_probe',tofile='prepared_early_tor_probe')),encoding='utf-8')

old=(PREV/'run_saved_cases.py').read_text(encoding='utf-8');new=old.replace("tier1_path=HERE.parent/'tier1_desktop_routing_summary.json'","tier1_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/qa/tier1_desktop_routing_summary.json'")
new=new.replace("if len(sys.argv)!=3:raise RuntimeError('Root168 receipt +explicit admitted case-index JSON required')","if len(sys.argv)!=5:raise RuntimeError('Root168 receipt, Root diagnostic authority path, independently supplied authority SHA and explicit four indices required')")
new=new.replace("indices=json.loads(sys.argv[2]);assert type(indices) is list and indices and len(set(indices))==len(indices) and all(type(v) is int and 0<=v<12 for v in indices)","indices=json.loads(sys.argv[4]);assert indices==[0,1,2,3]\n    diagnostic_authority_path=Path(sys.argv[2]);expected_diagnostic_authority_sha=sys.argv[3]\n    assert len(expected_diagnostic_authority_sha)==64 and hashlib.sha256(diagnostic_authority_path.read_bytes()).hexdigest()==expected_diagnostic_authority_sha\n    diagnostic_authority=json.loads(diagnostic_authority_path.read_text(encoding='utf-8'))\n    assert diagnostic_authority['result']=='READY_FOR_FOCUSED_QA' and diagnostic_authority['production_readiness']=='PASS_REUSED' and diagnostic_authority['case_indices']==indices")
new=new.replace("expected_root_gate=HERE.parent.parent/'orchestrator/pre_qa_desktop_routing_2.json'","expected_root_gate=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/orchestrator/pre_qa_desktop_routing_2.json'")
new=new.replace("authority_path=HERE.parent.parent/'orchestrator/desktop_routing_authority.json'","authority_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004/orchestrator/desktop_routing_authority.json'")
tree=ast.parse(new);assignment=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='expected_local' for t in n.targets))
lines=new.splitlines(True);start=sum(len(x) for x in lines[:assignment.lineno-1]);end=sum(len(x) for x in lines[:assignment.end_lineno])
pins={n:sha(OUT/n) for n in helpers+['early_tor_probe.py','early_tor_semantics.py','early_tor_fixture.json','early_tor_fixture_receipt.json']}
new=new[:start]+'    expected_local='+repr(pins)+'\n'+new[end:]
needle="    root_gate_sha256=hashlib.sha256(root_gate_path.read_bytes()).hexdigest()"
extra="""    authority_files=diagnostic_authority['prepared_files']
    assert set(authority_files)==set(expected_local)|{Path(__file__).name}
    assert all(authority_files[n]==h for n,h in expected_local.items())
    assert authority_files[Path(__file__).name]==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    assert diagnostic_authority['production_anchor_canonical']==expected_digest
    assert diagnostic_authority['production_gate_sha256']==hashlib.sha256(root_gate_path.read_bytes()).hexdigest()
    assert diagnostic_authority['source_pins']==expected_sources
"""
new=new.replace(needle,extra+needle).replace("HERE/'saved_cases_probe.py'","HERE/'early_tor_probe.py'").replace('CURRENT_DESKTOP_SAVED_MIGRATION_CASES; actual Root168 desktop-routing readiness and independent affected QA; prior completed cases not replayed','FOCUSED_EARLY_TOR_HMI; production168 readiness/offline reused exactly; separate Root diagnostic fixture authority; no prior campaign replay').replace('time.monotonic()-start<3060','time.monotonic()-start<330')
new=new.replace("'fresh_tier1_receipt':str(tier1_path),'fresh_tier1_sha256':tier1_sha256","'reused_tier1_receipt':str(tier1_path),'reused_tier1_sha256':tier1_sha256,'diagnostic_authority':str(diagnostic_authority_path),'diagnostic_authority_sha256_independent':expected_diagnostic_authority_sha")
(OUT/'run_early_tor.py').write_text(new,encoding='utf-8')
(OUT/'run_early_tor.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='used_saved_cases_2_wrapper',tofile='prepared_early_tor_wrapper')),encoding='utf-8')
for name in helpers+['early_tor_probe.py','early_tor_semantics.py','run_early_tor.py']:
    if name.endswith('.py'):compile((OUT/name).read_text(encoding='utf-8'),str(OUT/name),'exec')
pins['run_early_tor.py']=sha(OUT/'run_early_tor.py')
put('prepared_checkpoint.json',{'status':'PREPARATION_ONLY_NOT_NATIVE_AUTHORITY','files':pins,'condition_pins':condition_hashes,'fixture_sha256':sha(OUT/'early_tor_fixture.json'),'compile':'PASS_NON_IMPORTING','fixture_derivation':'Only diagnostic name and exact approved two events; every other raw base value unchanged','required_root_authority_schema':{'result':'READY_FOR_FOCUSED_QA','production_readiness':'PASS_REUSED','case_indices':[0,1,2,3],'production_anchor_canonical':'b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533','production_gate_sha256':'fe4e460869775e0734b70b7bbcb8eae9e3677adfacac0e7e79a4888cd0e133a9','prepared_files':'Exact checkpoint files dictionary including wrapper; no circular authority checksum','source_pins':'Exact nine unchanged production pins'},'command':'Python312 -B run_early_tor.py <old actual Root168 gate2 path> <Root diagnostic authority path> <independently supplied authority SHA> "[0,1,2,3]"'})
print(json.dumps({'compile':'PASS','files':pins,'fixture':sha(OUT/'early_tor_fixture.json')}))
