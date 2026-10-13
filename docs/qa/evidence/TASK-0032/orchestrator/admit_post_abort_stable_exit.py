"""Root admission of QA-only stable EXIT setup; no runtime/tests/production edits."""
from pathlib import Path
import hashlib,importlib.util,json,re,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032'
H=E/'qa_cycle_18/post_abort_stable_exit_v1';OLD=E/'qa_cycle_18/post_abort_confirm_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H))
from tools.qa import qa_harness as q
import source_expectations_confirm as o
pins={'freeze.json':'619683c91d1011d19056b14356304c17c80164c66d2a8ed714d389db29e0314d','recipe.json':'64fe8234fda7f46fe8775ff0583094690ca0b8230bdd20b5f52b1d517f0335c9','scoped.diff':'182aa831ffc79fece76105aa1644de120437516e57f173b9607714d207178c41','phase_checkpoint_offline.json':'368dd9f999c0748afcfafc4c6b9db4c79077c67292a209615b874b29a30c3fd1','reuse_decision.json':'cd9fe65d4784c744f678c8e862cb6ebe3cc89e15c0c2b97e1b64f840188f1cd9','current_profile.json':'1b2a2d94044626d01f3a6e58c09f80436f76c7ae2dc4075c4fc451d05917e396'}
for n,h in pins.items():assert sha(H/n)==h,n
for folder,digest,count in ((H,pins['freeze.json'],27),(OLD,'34ea3995c19f3973069f5a121b5457b8edebf82bc28c2a84c8c88da0f8585028',42)):
 assert sha(folder/'freeze.json')==digest
 f=read(folder/'freeze.json')['files'];assert len(f)==count
 for n,h in f.items():assert sha(folder/n)==h,n
approval=E/'orchestrator/exit_stale_setup_design_approval_20261011.json'
assert sha(approval)=='e196f951c87a21c12fe736e5a67d771aa5be21461245b701a263426be4eab235'
a=read(approval);r=read(H/'recipe.json');old=read(OLD/'recipe.json')
assert r['regular_production_count']==18 and r['routed_rework_label']==19 and not r['runtime_authorized'] and not r['source_edits']
assert r['stable_exit_gate']==a['predicate'] and r['stable_exit_wait_bounds']==a['wait_bounds']
assert r['exit_acquisition_s']==a['exit_acquisition_s']==3.25 and r['command_ttl_reserve_s']==2 and r['other_reserve_s']==.5
assert r['bounds']==old['bounds'] and r['diagnostic_bounds']==old['diagnostic_bounds'] and r['loss_seams']=={} and r['scope_rows']==['GEN2_CONFIRM_FOCUS']
assert r['proposed_output']==a['runtime_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_post_abort_stable_exit_v1' and not (ROOT/r['proposed_output']).exists()
assert r['source_checkpoint_sha256']==o.CHECKPOINT_SHA=='2f2fc7f7c511a63feda1d0512849da39d1e387496ef23be646806c74de7b2d89'
source=o.snapshot();assert source['count']==54 and source['unchanged']==51 and not source['mismatches'] and not o.preservation()['failures']
assert len(r['static_pins'])==r['static_pin_count']==98
assert {n:h for n,h in r['static_pins'].items() if n in old['static_pins']}==old['static_pins']
for n,h in r['static_pins'].items():assert sha(Path(n) if Path(n).is_absolute() else ROOT/n)==h,n
package=read(H/'package_manifest.json');assert len(package['files'])==42
for n,h in package['files'].items():assert sha(Path(package['path'])/n)==h,n
for n in r['runtime_files']+['supervisor.py','source_expectations_confirm.py','cleanup_steps.py','diagnostic_schema.mjs']:assert sha(H/n)==sha(OLD/n),n
for n in ('console_capture.mjs','confirm_second.mjs'):assert (H/n).read_text()==(OLD/n).read_text().replace('qa_cycle_18_post_abort_confirm_v1','qa_cycle_18_post_abort_stable_exit_v1'),n
before=(OLD/'running_exit.mjs').read_text();after=(H/'running_exit.mjs').read_text()
assert before[before.index('export function button'):before.index('// One managed CUA call')].strip()==after[after.index('export function button'):after.index('const attempted=')].strip()
cp=q.load_checkpoint(H/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp) and len(cp['checks'])==12
assert sum(row['status']=='PASS_REUSED' for row in cp['checks'])==11 and cp['production_delta']==[]
assert cp['old_running_exit4'].startswith('INVALIDATED_QA_DRIVER_ONLY') and all(row['check_id']!='T32-running-exit-helper4' for row in cp['checks'])
assert sha(E/'qa_cycle_18/post_abort_confirm_checkpoint_validated.json')==cp['original_checkpoint_sha256']=='3cdec03462611eda866f31d6c77856a66b85b88c1f13b6c5564d42e2c7f6626c'
runtime=o.facts()
for row in cp['checks']:
 fp=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata']);assert now==fp and fp['digest']==row['fingerprint_digest'],row['check_id']
 assert fp['metadata']['runtime']==runtime
 for n,h in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h,n
 if row['status']=='PASS_REUSED':assert row['provenance']['reason'] and row['reference']==cp['original_checkpoint_sha256']
fresh=[row for row in cp['checks'] if row['status']=='PASS_CURRENT'];assert len(fresh)==1 and fresh[0]['check_id']=='T32-stable-exit-helper6' and fresh[0]['scope_count']==6
reuse=read(H/'reuse_decision.json');assert reuse['production_delta']==[] and len(reuse['checks'])==11 and all(x['result']=='REUSE' for x in reuse['checks'])
assert reuse['invalidated']==['T32-running-exit-helper4 wholebatch'] and reuse['fresh']==['T32-stable-exit-helper6']
tests=read(H/'helper_stable_exit.json');log=(H/'helper_stable_exit.log').read_text();assert tests['exit']==0 and tests['only_affected_pure_QA_fixtures'] and all(re.search('^# '+n+' '+str(v)+'$',log,re.M) for n,v in (('tests',6),('pass',6),('fail',0),('skipped',0)))
gate=E/'orchestrator/pre_qa_32_post_abort_confirm_ready.json';assert sha(gate)=='aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a' and read(gate)['result']=='PRE_QA_READY'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
expected='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a';warning='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert q.sha256_json(read(anchor))==r['original_anchor_expected']==expected and q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json')))==r['warning_anchor_expected']==warning
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac' and sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
from preflight import profile_snapshot
pf=profile_snapshot(profile);assert pf==r['profile_facts'] and all(not x['present'] for x in pf['settings'].values())
count=0
for seal in E.rglob('*sealed_hashes.json'):
 for n,h in read(seal).items():
  p=ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n
  assert sha(p)==h,str(p);count+=1
assert count==4492
receipt={'schema':'task32_root_stable_exit_v1_admission','runtime_authorized':True,'helper_freeze_sha256':pins['freeze.json'],'recipe_sha256':pins['recipe.json'],'profile_facts':pf,'source_checkpoint_sha256':o.CHECKPOINT_SHA,'gate_sha256':sha(gate),'original_anchor_expected':expected,'warning_anchor_expected':warning,'validated_checkpoint_sha256':pins['phase_checkpoint_offline.json'],'output':r['proposed_output'],'pins':pins,'bounds':r['bounds'],'diagnostic_bounds':r['diagnostic_bounds'],'stable_exit_gate':a['predicate'],'stable_exit_wait_bounds':a['wait_bounds'],'exit_acquisition_s':3.25,'command_ttl_reserve_s':2,'other_reserve_s':.5,'regular_production_count':18,'routed_rework_label':19,'increment':0,'verified':{'helpers':27,'source':54,'static':98,'package':42,'historical_sealed_entries':count,'checkpoint_validator_errors':0,'fresh':'6 affected QA gate/driver fixtures','reused':11,'production_delta':[]},'rules':'ONE current owned session, required firstSTART->bounded existing-native postTOR gate->oneEXITConfirm->accepted durableABORT/fresh stopped then originalGEN2Confirm onepinch/oneadditionalSTART. No source edits, autoABORTretry, duration/guard/publication change, blindpinch, DOMConfirmfallback, pose-search/thirdentry/newloss/Meta/audio/warning/security trial. Exact expectedownedidentity independently bound before runningExit. Installedinventory before finitecredentials; actual native/package/service/trustedTLS before freshmanualenrollment. Insufficientgatewindow/rejection/newindependenterror records/stops/seals, no newtest/investigation; CloudXRconnection-only ownedcleanup and freshRootrestartadmission/manualenrollment allowed. Final independent frozen security/confidence reconciliation required before fullPASS. Source frozen; no Git authorized by runtime admission.','overall_Task7_pass':False,'git_actions_authorized':False}
dest=E/'orchestrator/qa18_post_abort_stable_exit_v1_admission.json';assert not dest.exists();dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'sealed_entries':count,'runtime_started':False}))
