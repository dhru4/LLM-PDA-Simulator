"""Root preservation of exact scoped FAIL; no diagnostic/test/repair/retry."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032';O=E/'qa_cycle_18_post_abort_stable_exit_v1_resume1';H=E/'qa_cycle_18/post_abort_stable_exit_resume1_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
pins={'sealed_hashes.json':'e0fed2f165467af122174655e993c9d3078c249596b26534aa2dc2947040348d','report.md':'0f840b7ce3ffb1997fd28d4d9488be37782010c06016644f981dcaf241229faf','verdict.json':'af5df8f1383e1b8fb00e6a2c6b0bf6c187158875e6bfbd18423b1b1b4d3e7af2','phase_checkpoint_final.json':'f6cd0d2db5796fdb5a0a769009b12b59c6227966c90c22966134a2ad8a03dace','final_comparison.json':'aaa8fccd444ce2da2d2154ed20ab6db320b6d4675d49ba0e815282589417f83c','final_reconciliation.json':'491a14052280a15c27559ca0262772e9549c5f76f21f9da36e15c99f63ca4161','failure_receipt.json':'c723e9ec0e2e7b4c03dd6124a1947d0e91046c5bd545d56941ae3f413b602e25','running_exit_batch.json':'2b2855fa11313b709ddc1565168080dbcd09337ebb4122dceb585ee53f7de9e8','confirm_second_batch.json':'ec3fc7e9a8aed53bf94c4d40ec6931dd5ef27a752a13e5ac75899b01242c54ef','command_journal.ndjson':'1eb454ec56f0eea1e2687ddbffd36e39664f96bf41d2e93e6297d250071749da','phase_final.json':'2d882abdda2cdfbe170a9403d9bc1c4fa32c30d1a82238fc85be0d91fcb82b2b'}
for n,h in pins.items():assert sha(O/n)==h,n
count=0
for seal in E.rglob('*sealed_hashes.json'):
 for n,h in read(seal).items():
  p=ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n
  assert sha(p)==h,str(p);count+=1
assert count==4662 and len(read(O/'sealed_hashes.json'))==105
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H));import source_expectations_confirm as o
from tools.qa import qa_harness as q
source=o.snapshot();assert source['count']==54 and not source['mismatches'] and not o.preservation()['failures']
assert sha(H/'freeze.json')=='d5276173ed81d4dbeb2c3805c831e01007c9b543264a07014975e5aed55c68dd'
for n,h in read(H/'freeze.json')['files'].items():assert sha(H/n)==h,n
r=read(H/'recipe.json');assert len(r['static_pins'])==98
for n,h in r['static_pins'].items():assert sha(Path(n) if Path(n).is_absolute() else ROOT/n)==h,n
assert not q.validate_checkpoint(q.load_checkpoint(H/'phase_checkpoint_offline.json'))
v=read(O/'verdict.json');assert v['verdict']=='FAIL' and v['first_failure']=='GEN2_CONFIRM_FOCUS' and v['accepted_START']==v['accepted_ABORT']==1 and v['second_pinch'] is False and v['entries']==2
rec=read(O/'final_reconciliation.json');assert rec['overall_Task7']=='FAIL' and rec['current_failure']['cause'].startswith('UNKNOWN') and rec['current_failure']['submitted_once'] is False
for group in ('eligible_prior_scopes',):
 for item in rec[group].values():assert sha(ROOT/item['path'])==item['sha256']
prior=rec['prior_reconciliation'];assert sha(ROOT/prior['path'])==prior['sha256']
assert read(O/'exit.json')=={'code':0,'natural':True} and read(O/'supervisor_cleanup.json')['passed'] and read(O/'credentials_cleanup.json')['all_absent']
assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='c86c4e862e772ba2b849983a6eae52393bf4ba7cc17d7a30e92da72817e4c674' and sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
from preflight import profile_snapshot
pf=profile_snapshot(profile);assert all(not x['present'] for x in pf['settings'].values())
dest=E/'orchestrator/qa18_stable_exit_resume1_final_review.json';assert not dest.exists()
receipt={'schema':'task32_root_stable_exit_resume1_failure','status':'HUMAN_REVIEW_REQUIRED','pins':pins,'sealed_entries':count,'current_entries':105,'source':54,'static':98,'helpers':25,'regular_production_count':18,'routed_QA_label':19,'increment':0,'cleanup':'PASS','source_changes':False,'current_profile':pf,'verdict':v,'current_failure':rec['current_failure'],'scoped_pass':rec['current_PASS_subsets'],'remaining_required':rec['remaining_required'],'research_dispatched':False,'retry_authorized':False,'full_Task7_pass':False,'git_actions':False}
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps({'receipt':str(dest),'sha256':sha(dest),'sealed_entries':count}))
