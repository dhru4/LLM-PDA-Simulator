"""Planning-only read-only checkpoint/dependency audit. No test or runtime launch."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));from tools.qa import qa_harness as q
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2)+'\n')
old=OUT.parent/'qa_cycle_2';cp_path=old/'phase_checkpoint_final.json'
assert sha(cp_path)=='4dbb18bfca269feac020195edb09e37bb963f4ca4203a01e3860c7f327f52ae3'
cp=q.load_checkpoint(cp_path);assert not q.validate_checkpoint(cp)
candidate=OUT.parent/'implementation/repair_02/checkpoint-after.json'
assert sha(candidate)=='9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0'
source=read(candidate)['files'];source_bad=[p for p,h in source.items() if sha(ROOT/p)!=h['sha256']];assert not source_bad
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
anchor_expected='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a';assert q.sha256_json(read(anchor))==anchor_expected
history={}
for cycle in (0,1,2):
    base=OUT.parent/f'qa_cycle_{cycle}';files=read(base/'sealed_hashes.json')
    failures=[p for p,h in files.items() if sha(base/p)!=h];assert not failures
    history[str(cycle)]={'sealed_count':len(files),'failures':failures,'seal_sha256':sha(base/'sealed_hashes.json')}
rows=[]
for row in cp['checks']:
    if row['status'] not in ('PASS_CURRENT','PASS_REUSED'):
        rows.append({'check_id':row['check_id'],'original_status':row['status'],'planning_decision':'REQUIRED_PENDING','reason':row['invalidation_reason']});continue
    fp=row['fingerprint_facts'];current=q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])
    comp=q.compare_fingerprints(fp,current)
    oldfiles={x['path']:x['sha256'] for x in fp['files']};changed=[x['path'] for x in current['files'] if oldfiles[x['path']]!=x['sha256']]
    native=row['check_id'].startswith('T32-native_');deps=row['dependency_facts'];drift=[]
    if native:
        for phase in ('runtime_before','runtime_after'):
            for path,record in deps[phase]['files'].items():
                current_hash=sha(path) if Path(path).is_file() else None
                if current_hash!=record['sha256']:drift.append({'reference':phase,'path':path,'then_sha256':record['sha256'],'current_sha256':current_hash})
        decision='HOLD_NATIVE_REUSE'
        reason='Passed observations retained; native reuse not admitted because raw profile drift has no approved Task32 exclusion and the ws adapter lacks before-launch byte provenance. Changed trusted endpoint/private launch recipe will also require fresh integration evidence.'
    else:
        runtime=deps.get('runtime',deps)
        for path,record in runtime.items():
            if isinstance(record,dict) and 'sha256' in record:
                current_hash=sha(path) if Path(path).is_file() else None
                if current_hash!=record['sha256']:drift.append({'path':path,'then_sha256':record['sha256'],'current_sha256':current_hash})
        decision='REUSE_ELIGIBLE_PENDING_ADMISSION' if comp['result']=='REUSE' and not drift else 'INVALIDATE'
        reason='Exact repository-harness file/metadata equality and independent binary byte comparison; final admission/dependency review still required after setup. No test rerun now.'
    rows.append({'check_id':row['check_id'],'original_status':row['status'],'planning_decision':decision,'fingerprint_comparison':comp,'repository_file_changes':changed,'external_dependency_changes':drift,'reason':reason})
save('reuse_audit.json',{'purpose':'READ_ONLY_PLANNING_NOT_QA_ADMISSION_OR_VERDICT','candidate_count':len(source),'source_mismatches':source_bad,'checkpoint_sha256':sha(cp_path),'anchor_canonical_sha256':anchor_expected,'prior_evidence':history,'checks':rows,'runtime_launched':False,'tests_run':False,'profile_exclusions':[],'old_files_modified':False})
print(json.dumps({'source51_unchanged':True,'history':history,'decisions':[{k:r[k] for k in ('check_id','planning_decision')} for r in rows]},indent=2))
