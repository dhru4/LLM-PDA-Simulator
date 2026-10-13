"""Root read-only admission: one failed input boundary, no tests/runtime launch."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032';H=E/'qa_cycle_18/post_abort_confirm_v1'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H))
from tools.qa import qa_harness as q
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def evidence_path(name):
 return ROOT/name if name.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/name
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pins={'freeze.json':'34ea3995c19f3973069f5a121b5457b8edebf82bc28c2a84c8c88da0f8585028','recipe.json':'1eb6521db99a56bca8d38f59355a9499efa030979ddbd675e700b677358b6b19','phase_checkpoint_offline.json':'bd5e2cedfddf07cd720956f2341dc162acfce07043a6e296092a8677aea20a7b','scoped.diff':'dbbbf4b62bca35446d8a24e440e895192411ff082715613b0852c7d10125e01d','reuse_decision.json':'b6dcd3371de44e1102edd742ddbbccbada45b02d8db711471d1c2ea37d2d2d66','repair_impact.json':'46876d5d0a249b4e147f7562e93031415aa2ab265db96928784384ec72506e78','current_profile.json':'5d1eceb674ba1ee68bc98924b114c6dca50bf1997b5f4017befc2c4a680a5163'}
for name,digest in pins.items():assert sha(H/name)==digest,name
frozen=read(H/'freeze.json')['files'];assert len(frozen)==42
for name,digest in frozen.items():assert sha(H/name)==digest,name
cp_path=E/'qa_cycle_18/post_abort_confirm_checkpoint_validated.json'
assert sha(cp_path)=='3cdec03462611eda866f31d6c77856a66b85b88c1f13b6c5564d42e2c7f6626c'
assert sha(E/'qa_cycle_18/post_abort_confirm_checkpoint_validation.json')=='7a027927771c39aa3f580296f961a96aa60466b44972e4a639336c41969e2842'
cp=q.load_checkpoint(cp_path);assert not q.validate_checkpoint(cp) and len(cp['checks'])==12
assert cp['regular_cycle']==18 and sum(row['status']=='PASS_REUSED' for row in cp['checks'])==8
o=load('root_confirm_source',H/'source_expectations_confirm.py');source=o.snapshot()
assert source['count']==54 and source['unchanged']==51 and not source['mismatches']
assert o.CHECKPOINT_SHA=='2f2fc7f7c511a63feda1d0512849da39d1e387496ef23be646806c74de7b2d89'
assert not o.preservation()['failures']
gate=E/'orchestrator/pre_qa_32_post_abort_confirm_ready.json'
assert sha(gate)=='aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a'
g=read(gate);assert g['result']=='PRE_QA_READY' and len(g['evidence'])==118 and not g['failed_required_ids']
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
expected='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a';warning_expected='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert q.sha256_json(read(anchor))==expected and q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json')))==warning_expected
recipe=read(H/'recipe.json');assert recipe['source_checkpoint_sha256']==o.CHECKPOINT_SHA and recipe['regular_production_count']==18
assert recipe['original_anchor_expected']==expected and recipe['warning_anchor_expected']==warning_expected
assert not recipe['runtime_authorized'] and not recipe['source_edits'] and not recipe['overall_pass']
assert len(recipe['static_pins'])==recipe['static_pin_count']==96
for name,digest in recipe['static_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else ROOT/name)==digest,name
package=read(H/'package_manifest.json');assert len(package['files'])==42
for name,digest in package['files'].items():assert sha(Path(package['path'])/name)==digest,name
old=E/'qa_cycle_18/deleted_program_reentry_resume1_v1'
for name in ('bootstrap.py','preflight.py','package_manifest.json','observation.py','residual_observation.py','publication.py','cleanup_steps.py','diagnostic_schema.mjs'):assert sha(H/name)==sha(old/name),name
assert (H/'supervisor.py').read_text()==(old/'supervisor.py').read_text().replace('import source_expectations_restore as o','import source_expectations_confirm as o')
for name in ('running_exit.mjs','console_capture.mjs'):assert (H/name).read_text()==(old/name).read_text().replace('qa_cycle_18_deleted_program_reentry_v1_resume1','qa_cycle_18_post_abort_confirm_v1'),name
old_recipe=read(old/'recipe.json');bounds=dict(old_recipe['bounds']);bounds['snapshots']=7;assert recipe['bounds']==bounds and bounds['max_trials']==2
diagnostic=dict(old_recipe['diagnostic_bounds']);diagnostic.update(connects=2,xr_entry_attempts=2,local_exit=1);assert recipe['diagnostic_bounds']==diagnostic
assert recipe['scope_rows']==['GEN2_CONFIRM_FOCUS'] and recipe['loss_seams']=={}
assert recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_post_abort_confirm_v1' and not (ROOT/recipe['proposed_output']).exists()
reuse=read(H/'reuse_decision.json');assert reuse['old_full_aggregates_invalidated'] and len(reuse['comparisons'])==8
for row in reuse['comparisons']:
 original=row['original_fingerprint'];ref=row['reference'];exclusions=row['projection_excludes']
 assert set(exclusions)<=set(o.DELTA)
 assert ref['files']==[r for r in original['files'] if r['path'] not in exclusions]
 assert ref['metadata']==original['metadata']
 now=q.fingerprint(ROOT,[r['path'] for r in ref['files']],ref['metadata']);assert now==row['current'] and q.compare_fingerprints(ref,now)['result']=='REUSE'
 for name,digest in row['evidence'].items():assert sha(evidence_path(name))==digest,name
for row in reuse['python_other_test_inventory']:assert sha(ROOT/row['path'])==row['sha256']
execution=E/'qa_cycle_18/post_abort_confirm_execution_projection.json';assert sha(execution)=='ae171700ff3ab9ddcd01d8ebdb112bd96fabb6d30d6dc5a2a94241f06a1d95b5'
interaction=(ROOT/'clients/xr_participant/interaction.js').read_bytes();assert interaction.count(b'  pose();\n')==1
assert hashlib.sha256(interaction.replace(b'  pose();\n',b'',1)).hexdigest()=='8907fa1698e4ffce41e41e0d36dad5d9c1e999dc46e05185de303cb1f810579c'
scopes={r['check_id']:r.get('scope_count') for r in cp['checks']};assert scopes['T32-javascript']==59 and scopes['T32-input8']==8 and scopes['T32-unittest']==493 and scopes['T32-composition-unit24']==24
for row in cp['checks']:
 for name,digest in row['evidence'].items():assert sha(evidence_path(name))==digest,name
unaffected={row['check_id']:row for row in cp['checks'] if row['status']=='PASS_REUSED' and row['check_id'] not in ('T32-javascript','T32-unittest')}
prior_checks=[{'check_id':ident,'status':'PASS_CURRENT','domains':['unaffected'],'dependencies':[],'fingerprint_digest':row['fingerprint_digest']} for ident,row in unaffected.items()]
prior_checks +=[{'check_id':ident,'status':'PASS_CURRENT','domains':['developer_input','composition_test'],'dependencies':[]} for ident in ('T32-javascript','T32-composition-unit24','T32-unittest')]
impact=q.repair_impact(list(o.DELTA),{'checks':prior_checks},cp['map'],current_fingerprints={ident:row['fingerprint_digest'] for ident,row in unaffected.items()})
assert impact==read(H/'repair_impact.json') and impact['result']=='DETERMINATE'
for phase,count in (('input',8),('composition',24),('helper_guard_final',2),('helper_confirm_corrected',3)):
 facts=read(H/(phase+'.json'));assert facts['exit']==0
 log=(H/(phase+'.log')).read_text();assert re.search(r'^# tests '+str(count)+r'$',log,re.M) if phase in ('input','helper_confirm_corrected') else re.search(r'Ran '+str(count)+r' tests',log)
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='653ad00d7ac13cfda50b25f13b3f9160b18bb618970dfa6ed677eb6255733177'
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
pf=load('root_confirm_preflight',H/'preflight.py').profile_snapshot(profile);assert pf==recipe['profile_facts'] and all(not r['present'] for r in pf['settings'].values())
count=0
for seal in E.rglob('*sealed_hashes.json'):
 for name,digest in read(seal).items():
  path=ROOT/name if name.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/name
  assert sha(path)==digest,str(path);count+=1
assert count==4401
receipt={'schema':'task32_root_post_abort_confirm_v1_admission','runtime_authorized':True,'helper_freeze_sha256':pins['freeze.json'],'recipe_sha256':pins['recipe.json'],'profile_facts':pf,'source_checkpoint_sha256':o.CHECKPOINT_SHA,'gate_sha256':sha(gate),'original_anchor_expected':expected,'warning_anchor_expected':warning_expected,'validated_checkpoint_sha256':sha(cp_path),'output':recipe['proposed_output'],'pins':pins,'bounds':bounds,'diagnostic_bounds':diagnostic,'regular_production_count':18,'increment':0,'verified':{'helpers':42,'source':54,'unchanged':51,'static':96,'package':42,'historical_sealed_entries':count,'checkpoint_validator_errors':0,'impact':'DETERMINATE','fresh':'input8/composition24/guard2/driver3','eligible_scoped_reuse':'59JS/493Python+6 unchanged checks'},'rules':'ONE focused current-generation Confirm acquisition after actual ABORTED reconnect. At most2 unchanged no_warning trials/2Connect/2Enter/1runningEXIT; first START/oneABORT is necessary setup, second onepinch requires neutral current0/0 then keyboard5/-5/stablefocus>=250ms and authoritative acceptedSTART2/ABORT1. No DOMConfirm fallback/pose-search/thirdentry/newloss/completion/Meta/warning/audio/desktop/security trials. Installedinventory before finitecredentials; actual native/package/service/TLS ready then fresh manualenrollment. Preserve strict identity/ownedcleanup and all evidence. New independent errors record/stop/report without investigation or newtests. CloudXRconnection-only issue may normalcleanup/seal and request fresh Root QA restart admission, without diagnosis/cycleincrement/staleDone/extendedlease. Source frozen; fullPASS requires final independent frozen security/confidence reconciliation. No Git authorized by runtime admission.','overall_Task7_pass':False,'git_actions_authorized':False}
dest=E/'orchestrator/qa18_post_abort_confirm_v1_admission.json';assert not dest.exists();dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'sealed_entries':count,'runtime_started':False}))
