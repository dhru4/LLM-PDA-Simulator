"""Independent migration gate/integrity/offline QA, no native launch."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-kit1103-profile1-preqa-anchor.json')
EXPECTED='2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0'
HEAD='663bc46017d6ddff83acb283a8615e2e9c90b546'
KIT='D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release'
OLD='D:/ov/kit-app-template/_build/windows-x86_64/release'
PROVENANCE='2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
def scope(name):
    authority=json.loads((ROOT/'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/preservation_before_migration_preqa.json').read_text(encoding='utf-8-sig'))
    rows=[]
    for group in ('protected','prior_evidence'):
        for row in authority[group]:
            actual=sha(ROOT/row['path']);expected=row['expected_sha256']
            rows.append({'group':group,'path':row['path'],'expected':expected,'actual':actual,'match':actual==expected})
    assert len(authority['protected'])==1273 and len(authority['prior_evidence'])==230
    checkpoint=json.loads((ROOT/'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/profile_registry_correction/source_checkpoint.json').read_text())
    for row in checkpoint['source_files'] + checkpoint['unchanged_other_candidate_files']:
        actual=sha(ROOT/row['path']);rows.append({'group':'candidate','path':row['path'],'expected':row['sha256'],'actual':actual,'match':actual==row['sha256']})
    refs={k:subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip() for k,args in
          {'branch':['branch','--show-current'],'head':['rev-parse','HEAD'],'task2_ref':['rev-parse','xr/task-02-webxr-streaming']}.items()}
    result={'rows':rows,'refs':refs,'groups':{'protected':1273,'prior_evidence':230,'candidate':8},'failed':[r['path'] for r in rows if not r['match']]}
    write(name,result)
    assert not result['failed'],result['failed']
    assert refs=={'branch':'codex/xr-task-03-meta-xr-simulator','head':HEAD,'task2_ref':HEAD}
    assert sha(ROOT/'apps/kit1103/application_provenance.json')==PROVENANCE
    assert sha(ROOT/'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json')=='8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
def main():
    scope('scope_before_profile1.json')
    record=q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
    gate=q.run_pre_qa_gate(ROOT,record,approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED)
    write('independent_pre_qa_profile1.json',gate)
    assert gate['result']=='PRE_QA_READY' and len(gate['evidence'])==141 and not gate['failed_required_ids']
    print('independent frozen gate PRE_QA_READY 141/141',flush=True)
    checks=[('applications',['tools/validate_applications.py']),('project',['tools/validate_project.py']),
            ('usd',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
            ('unit_discovery',['-m','unittest','discover','-s','tests','-v']),
            ('build_1',['tools/build_extension.py']),('build_2',['tools/build_extension.py'])]
    checks.extend([('targeted_migration',['-m','unittest','discover','-s','tests','-p','test_kit1103_migration.py','-v']),('targeted_meta',['-m','unittest','discover','-s','tests','-p','test_meta_xr_simulator.py','-v'])])
    for mode in ('desktop','xr'):
        checks.append(('foundation_'+mode,['tools/launch_simulator.py','--kit-root',OLD,'--mode',mode,'--dry-run']))
        checks.append(('migration_'+mode,['tools/launch_kit1103.py','--kit-root',KIT,'--mode',mode,'--dry-run']))
    for kind,kit in (('legacy',OLD),('migration',KIT)):
        for start in (False,True):
            args=['tools/launch_meta_xr_simulator.py','--kit-root',kit,'--dry-run']
            if kind=='migration':args+=['--migration-receipt','apps/kit1103/application_provenance.json']
            if start:args+=['--start-viewing']
            checks.append((kind+'_meta_'+('optin' if start else 'default'),args))
    results=[]
    for name,args in checks:
        started=time.monotonic();proc=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True,timeout=240)
        (OUT/('profile1_'+name+'.log')).write_text(proc.stdout+'\n'+proc.stderr,encoding='utf-8')
        result={'name':name,'argv':[sys.executable,*args],'exit_code':proc.returncode,'seconds':time.monotonic()-started}
        if name.startswith('build_'):result['zip_sha256']=sha(ROOT/'dist/llm_pda.simulator-0.8.0.zip')
        results.append(result);write('tier1_profile1_summary.json',{'status':'RUNNING' if proc.returncode==0 else 'FAIL','results':results})
        print(name,proc.returncode,flush=True)
        if proc.returncode!=0:return 1
    assert results[4]['zip_sha256']==results[5]['zip_sha256']=='584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4'
    assert 'Ran 379 tests' in (OUT/'profile1_unit_discovery.log').read_text()
    scope('scope_after_tier1_profile1.json')
    write('tier1_profile1_summary.json',{'status':'PASS','results':results,'native':'NOT_EXECUTED','original105_plus36':True,'gate_result':gate['result'],'gate_required_count':len(gate['evidence']),'expected_anchor_digest':EXPECTED,'source_checkpoint_matches':True})
    return 0
if __name__=='__main__':raise SystemExit(main())
