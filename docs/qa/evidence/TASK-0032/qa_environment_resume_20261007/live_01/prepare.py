import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));from tools.qa import qa_harness as q
spec=importlib.util.spec_from_file_location('old_qa_util',ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_2/offline.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2)+'\n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def current_dependencies():
    before=read(ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_2/feature_613dbf8b7e5949568135c2506faf3f96/runtime_dependencies_after.json')
    paths=list(before['files'])+['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js','C:/Program Files/Google/Chrome/Application/chrome.exe']
    return {'files':{p:sha(p) for p in paths},'python_node':old.facts(),'profile_exclusions':[]}
if __name__=='__main__':
    source=old.snapshot();assert not source['mismatches'];save('source_before.json',source)
    preserve=old.preservation();assert not preserve['failures'];save('preservation_before.json',preserve)
    history={}
    for cycle in (0,1,2):
        base=ROOT/f'docs/qa/evidence/TASK-0032/qa_cycle_{cycle}';seal=read(base/'sealed_hashes.json');assert all(sha(base/p)==h for p,h in seal.items());history[str(cycle)]=len(seal)
    save('historical_preservation_before.json',history)
    result=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=old.ANCHOR,expected_anchor_digest='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a')
    save('pre_qa_independent.json',result);assert result['result']=='PRE_QA_READY'
    checkpoint=q.load_checkpoint(ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_2/phase_checkpoint_final.json');reused=[]
    for row in checkpoint['checks']:
        if row['check_id'] not in ('T32-project','T32-usd','T32-unittest','T32-build','T32-javascript'):continue
        fp=row['fingerprint_facts'];current=q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata']);assert q.compare_fingerprints(fp,current)['result']=='REUSE'
        facts=row['dependency_facts'].get('runtime',row['dependency_facts']);actual=old.facts()
        assert all(actual[p]['sha256']==v['sha256'] for p,v in facts.items() if isinstance(v,dict) and 'sha256' in v)
        evidence=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=1 if row['check_id']=='T32-javascript' else 2,source_commit='a5d47674615134e88d353cd743f41386b336b79d',current_candidate='9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0',fingerprint_facts=current,dependency_facts=facts,reason='Exact current repository fingerprint and runtime binary equality independently verified; environment trust deployment does not change these isolated offline checks.')
        reused.append(evidence)
    save('offline_reuse.json',reused);save('dependency_before.json',current_dependencies())
    save('native_scope_decision.json',{'reuse':'Old native observations retained, not relabeled PASS_REUSED because recorded profile/ws gaps remain','fresh_required':'Minimal actual new deployment startup/public matching-frame/service health, then required browser-originated feature commands; no standalone rerun of old Node baseline','remaining_original_scope':'Full original Task32 R1; environment continuation not repair3','run_ceiling_seconds':840,'per_trial_limits':{'simulation_seconds':20,'wall_seconds':120,'updates':3000}})
    print(json.dumps({'gate':result['result'],'count':len(result['evidence']),'offline_reused':len(reused)}))
