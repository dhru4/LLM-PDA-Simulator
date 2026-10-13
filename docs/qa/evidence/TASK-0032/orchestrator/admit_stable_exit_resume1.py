"""Read-only Root verification of the owner's pending-enrollment resume."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032';H=E/'qa_cycle_18/post_abort_stable_exit_resume1_v1';OLD=E/'qa_cycle_18/post_abort_stable_exit_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
pins={'freeze.json':'d5276173ed81d4dbeb2c3805c831e01007c9b543264a07014975e5aed55c68dd','recipe.json':'f27610d2dc9ff294206623fb6be7088024f2214cb2658078bfe6f654b329f317','phase_checkpoint_offline.json':'7ef36e628d590369329f7b1373affbe368308fcf9c51b080462159c4ad740a86','scoped.diff':'ae8877b160a8f733ee3d1e623c2b42ad53688870e8de5727e0c3f930aa7e76e8','reuse_decision.json':'bb6ea2ff95e1d458588e93811fff49aeb3ea0a726943c0b7acd0bf3a0d22c62a','current_profile.json':'c4a7167dbc86211355940dfb4be15a70e173654f49113909a9d86545650e88b7'}
for n,h in pins.items():assert sha(H/n)==h,n
for folder,digest,count in ((H,pins['freeze.json'],25),(OLD,'619683c91d1011d19056b14356304c17c80164c66d2a8ed714d389db29e0314d',27)):
 assert sha(folder/'freeze.json')==digest
 frozen=read(folder/'freeze.json')['files'];assert len(frozen)==count
 for n,h in frozen.items():assert sha(folder/n)==h,n
old_receipt=E/'orchestrator/qa18_post_abort_stable_exit_v1_admission.json';assert sha(old_receipt)=='eaa68ea0e6b817129d1497d46333a672ad161bf764f2ef31977b5511e1aa6e96'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H))
from tools.qa import qa_harness as q
import source_expectations_confirm as o
source=o.snapshot();assert source['count']==54 and not source['mismatches'] and not o.preservation()['failures']
assert o.CHECKPOINT_SHA=='2f2fc7f7c511a63feda1d0512849da39d1e387496ef23be646806c74de7b2d89'
r=read(H/'recipe.json');old=read(OLD/'recipe.json');output='docs/qa/evidence/TASK-0032/qa_cycle_18_post_abort_stable_exit_v1_resume1'
assert r['proposed_output']==output and not (ROOT/output).exists() and not r['runtime_authorized']
for key in ('bounds','diagnostic_bounds','stable_exit_gate','stable_exit_wait_bounds','exit_acquisition_s','command_ttl_reserve_s','other_reserve_s','scope_rows','loss_seams','source_checkpoint_sha256','static_pins','runtime_files','regular_production_count','routed_rework_label'):assert r[key]==old[key],key
assert r['regular_production_count']==18 and r['routed_rework_label']==19 and r['scope_rows']==['GEN2_CONFIRM_FOCUS'] and not r['source_edits']
assert len(r['static_pins'])==98
for n,h in r['static_pins'].items():assert sha(Path(n) if Path(n).is_absolute() else ROOT/n)==h,n
for n in r['runtime_files']+['supervisor.py','source_expectations_confirm.py','cleanup_steps.py','diagnostic_schema.mjs','browser_recipe.md']:assert sha(H/n)==sha(OLD/n),n
for n in ('console_capture.mjs','confirm_second.mjs','running_exit.mjs','stable_exit_gate.mjs','test_stable_exit.mjs'):assert (H/n).read_text().replace('qa_cycle_18_post_abort_stable_exit_v1_resume1','qa_cycle_18_post_abort_stable_exit_v1')==(OLD/n).read_text(),n
cp=q.load_checkpoint(H/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp) and len(cp['checks'])==12 and all(x['status']=='PASS_REUSED' for x in cp['checks'])
runtime=o.facts()
for row in cp['checks']:
 fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata'])==fp and fp['digest']==row['fingerprint_digest'] and fp['metadata']['runtime']==runtime
 for n,h in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h,n
reuse=read(H/'reuse_decision.json');assert len(reuse['checks'])==12 and reuse['tests_executed']==0 and reuse['production_delta']==[] and not reuse['native_setup_reuse']
package=read(H/'package_manifest.json');assert len(package['files'])==42
for n,h in package['files'].items():assert sha(Path(package['path'])/n)==h,n
gate=E/'orchestrator/pre_qa_32_post_abort_confirm_ready.json';assert sha(gate)=='aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a' and read(gate)['result']=='PRE_QA_READY'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
assert q.sha256_json(read(anchor))==r['original_anchor_expected']=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json')))==r['warning_anchor_expected']=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='c35a03a0f54d18d0d3a7739e2c13c8da9cd6f5ca5e95266d958dea802c94475d' and sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
from preflight import profile_snapshot
pf=profile_snapshot(profile);assert pf==r['profile_facts'] and all(not x['present'] for x in pf['settings'].values())
count=0
for seal in E.rglob('*sealed_hashes.json'):
 for n,h in read(seal).items():
  p=ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n
  assert sha(p)==h,str(p);count+=1
assert count==4557
receipt=read(old_receipt);receipt.update(schema='task32_root_stable_exit_resume1_admission',helper_freeze_sha256=pins['freeze.json'],recipe_sha256=pins['recipe.json'],profile_facts=pf,validated_checkpoint_sha256=pins['phase_checkpoint_offline.json'],output=output,pins=pins,owner_direction='do the enrollment again. i am back',previous_admission_sha256=sha(old_receipt),verified={'helpers':25,'source':54,'static':98,'package':42,'historical_sealed_entries':count,'checkpoint_validator_errors':0,'fresh_tests':0,'reused_checks':12,'production_delta':[],'namespace_only_inverse_matches':5})
dest=E/'orchestrator/qa18_stable_exit_resume1_admission.json';assert not dest.exists();dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'sealed_entries':count,'runtime_started':False}))
