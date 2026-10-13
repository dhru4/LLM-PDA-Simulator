import sys,json,hashlib,difflib,ast
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=N/'combined_reentry_v3';Q=E/'qa_cycle_17'
sys.path[:0]=[str(R),str(Q),str(H)]
import source_expectations_v17 as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
recipe=read(H/'recipe.json');source=o.snapshot();assert source['count']==54 and not source['mismatches']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
gate=E/'orchestrator/pre_qa_28_placement_batch_ready.json';assert sha(gate)=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
static={p:sha(Path(p) if Path(p).is_absolute() else R/p) for p in recipe['static_pins']};assert static==recipe['static_pins']
package=read(H/'package_manifest.json');assert all(sha(Path(package['path'])/p)==h for p,h in package['files'].items())
profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'));assert profile==recipe['profile_facts']==read(H/'current_profile.json')
prior=E/'qa_cycle_17_browser_residual_v1_resume2';assert sha(prior/'sealed_hashes.json')=='54a83e1dd5d5fa0cd5b6931cf3bfe13ed03ef6a819ef6ac6373cc4df44cefd57'
assert all(sha(prior/p)==h for p,h in read(prior/'sealed_hashes.json').items())
# Verify the exact previous sealed-history chain; execute only its read/hash segment.
previous=(prior/'finalize.py').read_text();segment=previous[previous.index('prior=(E/'):previous.index('checks=read(N/')]
ns={'read':read,'sha':sha,'E':E,'Q':Q,'N':prior,'o':o};exec(segment,ns)
comparisons=[];cp=q.load_checkpoint(Q/'phase_checkpoint_offline.json')
for row in cp['checks']:
    if row['status'] not in ('PASS_CURRENT','PASS_REUSED'):continue
    old=row['fingerprint_facts'];now=q.fingerprint(R,[r['path'] for r in old['files']],old['metadata'])
    result=q.compare_fingerprints(old,now);comparisons.append({'check_id':row['check_id'],'comparison':result,'prior_status':row['status']})
    assert result['result']=='REUSE'
for path in H.glob('*.py'):ast.parse(path.read_text())
assert len(read(H/'tests.json'))==2 and all(x['exit_code']==0 for x in read(H/'tests.json'))
save('preparation_verification.json',{'source54':source,'static_pins_exact':len(static),'renderer_files_exact':len(package['files']),'gate_sha256':sha(gate),'supplied_anchors_verified':True,'profile':profile,'prior_sealed_files_exact':ns['count']+len(read(prior/'sealed_hashes.json')),'protected':ns['pres'],'runtime':o.facts(),'offline_comparisons':comparisons,'runtime_executed':False,'production_edits':False,'known_reentry_cause':'UNKNOWN','regular_cycle':17})
old=N/'reentry_v1';diff=''
for name in ('supervisor.py','native_observer.py','recipe.json'):
    diff+=''.join(difflib.unified_diff((old/name).read_text().splitlines(True),(H/name).read_text().splitlines(True),fromfile='reentry_v1/'+name,tofile='combined_reentry_v3/'+name))
(H/'scoped.diff').write_text(diff,encoding='utf-8')
save('reused_helper_tests.json',{'count':9,'source_freeze_sha256':sha(N/'reentry_v1/freeze.json'),'source_tests_sha256':sha(N/'reentry_v1/tests.json'),'cleanup_and_schema_identical':all(sha(H/p)==sha(N/'reentry_v1'/p) for p in ('cleanup_steps.py','diagnostic_schema.mjs','test_cleanup_steps.py')),'collector_only_output_suffix_changed':(H/'console_capture.mjs').read_text().replace('qa_cycle_18_combined_reentry_v3','qa_cycle_18_reentry_v1')==(N/'reentry_v1/console_capture.mjs').read_text(),'new_affected_tests':7})
assert read(H/'reused_helper_tests.json')['cleanup_and_schema_identical'] and read(H/'reused_helper_tests.json')['collector_only_output_suffix_changed']
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(H.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False,'source54_unchanged':True,'regular_cycle':17,'phase':'running EXIT first; aborted generation2; COMPLETE generation3; final stopped profile loss'})
print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'verification':sha(H/'preparation_verification.json'),'files':len(read(H/'freeze.json')['files']),'prior':ns['count']+len(read(prior/'sealed_hashes.json')),'offline_checks':len(comparisons)}))
