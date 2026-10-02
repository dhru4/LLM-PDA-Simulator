from pathlib import Path
import copy, datetime, hashlib, json, os, re, subprocess, sys, zipfile
ROOT = Path.cwd()
OUT = ROOT / 'docs/qa/evidence/TASK-0026/qa_cycle_0'
ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/task0-reference-preqa-anchor.json')
EXPECTED_DIGEST = 'f6fbeba35393f3de915155767fbba206b8204030edd5506da5215a09ac04afb4'
BASE = 'ed505ed37ea917c95188d1f9576020e803150406'
OLD = '200f07993a3619afb5899071eb90c22bac48140a'
MANIFEST = ROOT / 'docs/tasks/active/TASK-0026-task0-authority-reference.md'
sys.path.insert(0, str(ROOT / 'tools/qa'))
import qa_harness

def sha(data): return hashlib.sha256(data).hexdigest()
def write(name, value): (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')
def git(*args):
    p = subprocess.run(['git', *args], cwd=ROOT, capture_output=True)
    assert p.returncode == 0, p.stderr.decode(errors='replace')
    return p.stdout

def snapshot():
    paths = set()
    for name in ['extension', 'scenes', 'scenarios', 'conditions', 'tools', 'tests', 'apps', 'docs/memory', 'docs/qa', 'docs/agents']:
        directory = ROOT / name
        for p in directory.rglob('*'):
            rel = p.relative_to(ROOT).as_posix()
            if p.is_file() and '__pycache__' not in p.parts and not rel.startswith('docs/qa/evidence/'):
                paths.add(rel)
    paths.update(['AGENTS.md','PROJECT_RULES.md','VERSION','README.md','.gitattributes','docs/XR_WEBXR_GOVERNANCE.md','docs/XR_APPLICATION_ARCHITECTURE.md','docs/DEVELOPMENT_WORKFLOW.md','docs/TEST_MATRIX.md','docs/RELEASE_PROCESS.md'])
    for p in (ROOT / 'docs/qa/evidence/TASK-0025').rglob('*'):
        if p.is_file(): paths.add(p.relative_to(ROOT).as_posix())
    return {rel:sha((ROOT/rel).read_bytes()) for rel in sorted(paths) if (ROOT/rel).is_file()}

summary = {'schema':'llm_pda_task_0026_independent_qa_v1', 'cycle':0, 'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'verdict':'FAIL', 'runtime_status':'NOT_EXECUTED', 'runtime_applicability':'inapplicable to approved metadata-only repair; XR TASK-0025 not assessed', 'results':[]}
try:
    before = snapshot()
    write('candidate_fingerprints_before.json', before)
    (OUT/'git_status_before.txt').write_bytes(git('status','--short'))
    anchor_bytes = ANCHOR.read_bytes()
    anchor = json.loads(anchor_bytes)
    canonical_digest = sha(json.dumps(anchor,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8'))
    assert canonical_digest == EXPECTED_DIGEST, 'independently supplied anchor digest mismatch'
    approval = {'task_id':'TASK-0026','task_revision':'task0-reference-r1','trust_design_revision':'task0-reference-r1','source_commit':BASE,'researcher_approval_reference':'2026-10-02-explicit-approval-of-one-AGENTS-reference-repair'}
    assert all(anchor[k] == v for k,v in approval.items()), 'approval tuple mismatch'
    record = qa_harness.parse_pre_qa_manifest(MANIFEST)
    assert record['obligations'] == anchor['obligations'], 'candidate obligations differ from independently verified anchor'
    prior_gate = json.loads((ROOT/'docs/qa/evidence/TASK-0026/pre_qa_ready.json').read_text())
    assert prior_gate['result'] == 'PRE_QA_READY' and prior_gate['approval_tuple'] == approval and prior_gate['approved_anchor_digest'] == EXPECTED_DIGEST
    catalog = json.loads((ROOT/'docs/memory/repository_memory_v1.json').read_text())
    catalog_expected = anchor['obligations'][0]['expected']
    assert catalog == catalog_expected, 'whole catalog differs from frozen expected catalog'
    baseline_catalog = json.loads(git('show', BASE+':docs/memory/repository_memory_v1.json'))
    expected_from_baseline = copy.deepcopy(baseline_catalog)
    decision = next(x for x in expected_from_baseline['decisions'] if x['decision_id']=='dec-class-a-separate-exact-approval')
    ref = next(x for x in decision['source_refs'] if x['path']=='AGENTS.md')
    ref.update(commit=BASE,blob_oid='47bd6badce4ff90688c9e5ef15cc1ee4d73d3b95',sha256='96f66917af4dce466cde7fe539b8c0c3edf2f20ced4e774ff3e0da964679f3ab')
    assert expected_from_baseline == catalog, 'catalog has changes beyond exact approved three fields'
    agents = (ROOT/'AGENTS.md').read_bytes()
    accepted = git('show',BASE+':AGENTS.md')
    assert agents == accepted, 'current AGENTS differs from accepted Task 0 bytes'
    assert sha(agents) == ref['sha256'], 'accepted AGENTS SHA256 mismatch'
    assert git('rev-parse',BASE+':AGENTS.md').decode().strip() == ref['blob_oid'], 'accepted AGENTS blob mismatch'
    def section(data): return data.split(b'## Task control',1)[1].split(b'\n## ',1)[0]
    assert section(git('show',OLD+':AGENTS.md')) == section(accepted), 'cited Task control changed through Task 0'
    protected = ['AGENTS.md','docs/XR_WEBXR_GOVERNANCE.md','tools/memory','tests/test_repository_memory.py','PROJECT_RULES.md','docs/DEVELOPMENT_WORKFLOW.md','docs/TEST_MATRIX.md','docs/RELEASE_PROCESS.md','extension','scenes','scenarios','conditions']
    protected_diff = git('diff',BASE,'--',*protected)
    assert not protected_diff, 'protected implementation/code/test/policy diff detected'
    assert not git('status','--porcelain','--untracked-files=all','--','tools/memory','tests/test_repository_memory.py')
    catalog_diff = git('diff','--','docs/memory/repository_memory_v1.json')
    (OUT/'catalog.diff').write_bytes(catalog_diff)
    numstat = git('diff','--numstat','--','docs/memory/repository_memory_v1.json').decode().strip()
    assert numstat == '1\t1\tdocs/memory/repository_memory_v1.json', numstat
    write('independent_scope_proof.json', {'anchor_canonical_sha256':canonical_digest,'anchor_raw_sha256':sha(anchor_bytes),'approval_tuple':approval,'candidate_obligation_digest':qa_harness.pre_qa_obligation_digest(record),'whole_catalog_matches_frozen_expected':True,'exact_only_three_field_catalog_delta':True,'accepted_current_agents_bytes_identical':True,'accepted_agents_sha256':sha(agents),'task_control_before_after_identical':True,'protected_paths':protected,'protected_diff_empty':True,'catalog_numstat':numstat,'branch':git('branch','--show-current').decode().strip(),'candidate_commit':git('rev-parse','HEAD').decode().strip()})
    commands = [
      ('pre_qa', ['tools/qa/qa_harness.py','pre-qa',str(MANIFEST),'--root',str(ROOT),'--approved-anchor',str(ANCHOR),'--expected-anchor-digest',EXPECTED_DIGEST]),
      ('memory_validator',['tools/memory/repository_memory.py','validate','--catalog','docs/memory/repository_memory_v1.json','--root','.']),
      ('memory_tests',['-m','unittest','discover','-s','tests','-p','test_repository_memory.py','-v']),
      ('project_validation',['tools/validate_project.py']),
      ('usd_validation',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
      ('full_unit_regression',['-m','unittest','discover','-s','tests','-v']),
      ('extension_build',['tools/build_extension.py']),
    ]
    for name,args in commands:
        started = datetime.datetime.now(datetime.timezone.utc).isoformat()
        p = subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True)
        log = OUT/(name+'.log')
        log.write_bytes(p.stdout+p.stderr)
        result = {'name':name,'argv':[sys.executable,*args],'started_utc':started,'exit_code':p.returncode,'log':log.relative_to(ROOT).as_posix(),'output_sha256':sha(log.read_bytes())}
        summary['results'].append(result)
        write('summary.json',summary)
        print(name, 'exit='+str(p.returncode), flush=True)
        assert p.returncode == 0, name+' failed; see '+str(log)
        if name=='pre_qa':
            current_gate=json.loads(p.stdout)
            assert current_gate['result']=='PRE_QA_READY' and current_gate['approval_tuple']==approval
            write('pre_qa_independent.json',current_gate)
        if name=='memory_tests': assert re.search(rb'Ran 30 tests',p.stderr+p.stdout), 'expected 30 memory tests'
        if name=='full_unit_regression': assert re.search(rb'Ran 347 tests',p.stderr+p.stdout), 'expected 347 full tests'
    after = snapshot()
    write('candidate_fingerprints_after.json',after)
    assert before == after, 'candidate artifacts changed during QA'
    assert ANCHOR.read_bytes() == anchor_bytes, 'external anchor changed during QA'
    package = ROOT/'dist/llm_pda.simulator-0.8.0.zip'
    with zipfile.ZipFile(package) as z:
        names = z.namelist()
        assert 'config/extension.toml' in names and 'llm_pda_simulator/extension.py' in names
        assert not any(n.startswith(('extension/','apps/')) for n in names)
    summary['normal_extension_package']={'path':package.relative_to(ROOT).as_posix(),'sha256':sha(package.read_bytes()),'direct_import_layout':True,'xr_app_in_package':False}
    summary['candidate_fingerprints_identical_before_after']=True
    summary['all_acceptance_criteria_pass']=True
    summary['verdict']='PASS'
except Exception as exc:
    summary['failure']=type(exc).__name__+': '+str(exc)
    import traceback
    (OUT/'failure.log').write_text(traceback.format_exc(),encoding='utf-8')
    print(summary['failure'],flush=True)
summary['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
write('summary.json',summary)
print('VERDICT '+summary['verdict'],flush=True)
sys.exit(0 if summary['verdict']=='PASS' else 1)
