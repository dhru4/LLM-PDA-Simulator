"""Root read-only evidence preservation check; no diagnostics or test replay."""
from pathlib import Path
import hashlib,importlib.util,json,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032'
OUT=E/'qa_cycle_18_post_abort_confirm_v1';H=E/'qa_cycle_18/post_abort_confirm_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
pins={'sealed_hashes.json':'f0f27569b11b4ccd1c1c9ddf5946c676545dda100370b06a4f4eb3d633873477','report.md':'d2baf5e958cfc6f9ec237f8643150f5378f9ec8ce5f982c3f2b3b16331372828','verdict.json':'c183eebe324e41d855f2c97c2a1e33e84a53424cc97d876793927b633243d442','phase_checkpoint_final.json':'2f2a9658121cf330bfbcf8501f736cd65251cd48bfd802eb62e1445aa7e1df20','final_comparison.json':'374368aa1e45965484f7f0e9824b269ed6066fa4eb898c8435def0c1bfb20b51','final_reconciliation.json':'9297cb957ca22760b3dfe6ae5e578ef4eaba55cd02edc72af214a109c79c036c'}
for name,digest in pins.items():assert sha(OUT/name)==digest,name
assert len(read(OUT/'sealed_hashes.json'))==91
count=0
for seal in E.rglob('*sealed_hashes.json'):
 for name,digest in read(seal).items():
  p=ROOT/name if name.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/name
  assert sha(p)==digest,str(p);count+=1
assert count==4492
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H))
import source_expectations_confirm as o
source=o.snapshot();assert source['count']==54 and not source['mismatches'] and source['unchanged']==51
assert not o.preservation()['failures']
assert sha(H/'freeze.json')=='34ea3995c19f3973069f5a121b5457b8edebf82bc28c2a84c8c88da0f8585028'
for name,digest in read(H/'freeze.json')['files'].items():assert sha(H/name)==digest,name
for name,digest in read(H/'recipe.json')['static_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else ROOT/name)==digest,name
v=read(OUT/'verdict.json');assert v['verdict']=='FAIL' and v['accepted_ABORT']==0 and v['rejected_ABORT']==1 and v['entries']==1
f=read(OUT/'failure_receipt.json');assert f['id']=='EXIT_STOP_UNCONFIRMED' and f['audit']['reason']=='stale' and f['audit']['accepted'] is False and f['native_boundary']['runtime_state']=='running'
c=read(OUT/'final_comparison.json');assert c['guard_and_cleanup']['passed'] and c['owned_exit']=={'code':0,'natural':True} and c['no_listeners'] and c['ephemeral_credentials_absent'] and c['persistent_TLS_preserved']
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)==c['profile_after']['raw_sha256']=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac'
assert all(not r['present'] for r in c['profile_after']['settings'].values())
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
dest=E/'orchestrator/qa18_post_abort_setup_failure_review.json';assert not dest.exists()
receipt={'schema':'task32_root_setup_failure_preservation','pins':pins,'sealed_entries':count,'current_entries':91,'source':54,'unchanged':51,'helpers':42,'static':96,'failure':f['id'],'audit':f['audit'],'native_boundary':f['native_boundary'],'verdict':v,'cleanup':'PASS','profile_after':c['profile_after'],'diagnosis_performed':False,'source_changes':False,'runtime_repeated':False,'regular_cycle':18,'owner_followup':'fix this issue and continue with the test again','full_Task7_pass':False,'git_actions':False}
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'receipt':str(dest),'sha256':sha(dest),'sealed_entries':count,'diagnosis':False}))
