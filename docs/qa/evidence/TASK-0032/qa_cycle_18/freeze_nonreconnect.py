import sys,json,ast,difflib
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=N/'remaining_nonreconnect_v1';B=N/'reentry_v1';Q=E/'qa_cycle_17'
sys.path[:0]=[str(R),str(Q),str(H)]
import source_expectations_v17 as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
assert not (H/'freeze.json').exists()
recipe=read(H/'recipe.json');source=o.snapshot();assert source['count']==54 and not source['mismatches']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
gate=E/'orchestrator/pre_qa_28_placement_batch_ready.json';assert sha(gate)=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
static={p:sha(Path(p) if Path(p).is_absolute() else R/p) for p in recipe['static_pins']};assert static==recipe['static_pins']
package=read(H/'package_manifest.json');assert all(sha(Path(package['path'])/p)==h for p,h in package['files'].items())
profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'));assert profile==recipe['profile_facts']==read(H/'current_profile.json')
desktop=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim/0.1/user.config.json');assert sha(desktop)=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
admission=read(E/'orchestrator/qa18_combined_reentry_v3_admission.json');count=0;seals=[]
for item in admission['independent_review']['sealed_receipts']:
    path=R/item['path'];assert sha(path)==item['sha256'];files=read(path);assert len(files)==item['count']
    for p,h in files.items():
        target=R/p if p.replace(chr(92),'/').startswith('docs/') else path.parent/p
        assert target.resolve().is_relative_to(R) and sha(target)==h;count+=1
    seals.append(item)
assert count==3779
prior=E/'qa_cycle_18_combined_reentry_v3';path=prior/'sealed_hashes.json';assert sha(path)=='4f7404ea34ac83e38ef75d1b80af22538e1ad079f952157eaaea09e627de1249';files=read(path);assert len(files)==113
for p,h in files.items():assert sha(prior/p)==h;count+=1
seals.append({'path':str(path.relative_to(R)),'sha256':sha(path),'count':113})
pres=o.preservation();assert not pres['failures']
comparisons=[]
for row in q.load_checkpoint(Q/'phase_checkpoint_offline.json')['checks']:
    if row['status'] not in ('PASS_CURRENT','PASS_REUSED'):continue
    old=row['fingerprint_facts'];now=q.fingerprint(R,[r['path'] for r in old['files']],old['metadata']);result=q.compare_fingerprints(old,now);assert result['result']=='REUSE'
    comparisons.append({'check_id':row['check_id'],'status':'PASS_REUSED','comparison':result,'source_checkpoint':str((Q/'phase_checkpoint_offline.json').relative_to(R)),'source_checkpoint_sha256':sha(Q/'phase_checkpoint_offline.json'),'fingerprint_facts':now})
for p in H.glob('*.py'):ast.parse(p.read_text())
assert read(H/'tests.json')['exit_code']==0 and read(H/'tests.json')['tests']==3
verbatim=['bootstrap.py','preflight.py','package_manifest.json','observation.py','residual_observation.py','publication.py','supervisor.py','cleanup_steps.py','diagnostic_schema.mjs']
assert all(sha(H/p)==sha(B/p) for p in verbatim)
assert (H/'console_capture.mjs').read_text().replace('qa_cycle_18_remaining_nonreconnect_v1','qa_cycle_18_reentry_v1')==(B/'console_capture.mjs').read_text()
save('reused_helper_tests.json',{'count':9,'source_freeze_sha256':sha(B/'freeze.json'),'source_test_result_sha256':sha(B/'tests.json'),'verbatim_files':{p:sha(H/p) for p in verbatim},'collector_only_explicit_output_suffix_changed':True,'affected_fresh_tests':3})
save('preparation_verification.json',{'source54':source,'static_pins_exact':len(static),'renderer_files_exact':len(package['files']),'gate_sha256':sha(gate),'supplied_anchors_verified':True,'profile':profile,'desktop_profile_sha256':sha(desktop),'prior_sealed_files_exact':count,'sealed_receipts':seals,'protected':pres,'runtime':o.facts(),'offline_comparisons':comparisons,'runtime_executed':False,'production_edits':False,'regular_cycle':17,'deferred_reentry_not_fixed':True})
diff=''
for name in ('native_observer.py','console_capture.mjs','recipe.json','current_profile.json'):
    diff+=''.join(difflib.unified_diff((B/name).read_text().splitlines(True),(H/name).read_text().splitlines(True),fromfile='reentry_v1/'+name,tofile='remaining_nonreconnect_v1/'+name))
(H/'scoped.diff').write_text(diff,encoding='utf-8')
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(H.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False,'source54_unchanged':True,'regular_cycle':17,'phase':'one stopped EMPTY native-profile loss; zero trials; reconnect owner-deferred'})
print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'verification':sha(H/'preparation_verification.json'),'files':len(read(H/'freeze.json')['files']),'prior':count,'offline_reused':len(comparisons),'profile':profile['raw_sha256']}))
