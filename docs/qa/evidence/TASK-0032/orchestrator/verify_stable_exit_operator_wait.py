"""Preserve incomplete enrollment attempt; no tests/diagnostics/restart."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032';O=E/'qa_cycle_18_post_abort_stable_exit_v1';H=E/'qa_cycle_18/post_abort_stable_exit_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
pins={'sealed_hashes.json':'e116fd6733d82dbb5385b9c5fed32515daa2ab156b4bb2d94555711e55d81dd9','report.md':'60fb906a782cb3879a41c87773f2bf53da1ab6e1b70413b93adbcd6da8e240e6','verdict.json':'60adb5ea9a2ff723319387cddf02a177acc17c93378a80e59e95a1f2d9a0d4db','operator_wait_checkpoint.json':'cc5664e11e241881494554e12a0baaf3b28a0ddabfb04329d53b80d203bd6740','final_comparison.json':'c80f2ed425bd125af62b7181f51e44dd8f42cbad9794254d909a8952675f3c86'}
for n,h in pins.items():assert sha(O/n)==h,n
count=0
for seal in E.rglob('*sealed_hashes.json'):
 for n,h in read(seal).items():
  p=ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n
  assert sha(p)==h,str(p);count+=1
assert count==4557 and len(read(O/'sealed_hashes.json'))==65
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H));import source_expectations_confirm as o
source=o.snapshot();assert source['count']==54 and not source['mismatches'] and not o.preservation()['failures']
assert sha(H/'freeze.json')=='619683c91d1011d19056b14356304c17c80164c66d2a8ed714d389db29e0314d'
for n,h in read(H/'freeze.json')['files'].items():assert sha(H/n)==h,n
r=read(H/'recipe.json');assert len(r['static_pins'])==98
for n,h in r['static_pins'].items():assert sha(Path(n) if Path(n).is_absolute() else ROOT/n)==h,n
cp=read(O/'operator_wait_checkpoint.json');v=read(O/'verdict.json');assert cp['cleanup_complete'] and v['participant_actions']==v['trials']==0 and not v['post_tor_gate_invoked'] and not v['new_product_failure'] and v['status']=='OPERATOR_WAIT_NOT_EXECUTED'
assert read(O/'exit.json')=={'code':0,'natural':True} and read(O/'supervisor_cleanup.json')['passed'] and read(O/'credentials_cleanup.json')['all_absent']
assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)==cp['current_profile']['raw_sha256']=='c35a03a0f54d18d0d3a7739e2c13c8da9cd6f5ca5e95266d958dea802c94475d'
assert all(not x['present'] for x in cp['current_profile']['settings'].values()) and sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
dest=E/'orchestrator/qa18_stable_exit_operator_wait_final_review.json';assert not dest.exists()
receipt={'schema':'task32_root_operator_wait_preservation','status':'BLOCKED_PENDING_MANUAL_ENROLLMENT','pins':pins,'sealed_entries':count,'current_entries':65,'source':54,'static':98,'helpers':27,'regular_production_count':18,'routed_QA_label':19,'increment':0,'cleanup':'PASS','production_changes':False,'current_profile':cp['current_profile'],'verdict':v,'resume':'Retain eligible source/offline/helper evidence. One fresh bounded session under new exact Root current-profile/output admission and genuine manual enrollment, then only stable EXIT setup/original GEN2_CONFIRM_FOCUS/frozen reconciliation. No stale Done/proof/admission reuse, full-suite replay, new research or production cycle.','full_Task7_pass':False,'git_actions':False}
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps({'receipt':str(dest),'sha256':sha(dest),'sealed_entries':count}))
