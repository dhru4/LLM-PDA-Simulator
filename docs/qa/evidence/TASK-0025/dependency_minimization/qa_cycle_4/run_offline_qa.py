from pathlib import Path
import datetime,hashlib,json,re,subprocess,sys,tomllib
ROOT=Path.cwd(); OUT=ROOT/'docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4'
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/xr-task-01-r2-minimal-foundation-preqa-anchor.json')
EXPECTED='eac7b49a814f460f73532f1ae6cd81380d1aafc6e62033e216c89d9eb0da14e5'
BASE='ed505ed37ea917c95188d1f9576020e803150406'; KIT=Path('D:/ov/kit-app-template/_build/windows-x86_64/release')
sys.path.insert(0,str(ROOT/'tools/qa')); import qa_harness

def sha(b):return hashlib.sha256(b).hexdigest()
def write(n,v):(OUT/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',encoding='utf-8')
def git(*args):
 p=subprocess.run(['git',*args],cwd=ROOT,capture_output=True);assert p.returncode==0,p.stderr.decode(errors='replace');return p.stdout

def fingerprint():
 paths=[]
 for name in ['extension','scenes','scenarios','conditions','tools','tests','apps','docs/memory','docs/agents']:
  paths.extend(p for p in (ROOT/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 paths.extend(ROOT/n for n in ['AGENTS.md','PROJECT_RULES.md','VERSION','README.md','.gitattributes','docs/XR_WEBXR_GOVERNANCE.md','docs/XR_APPLICATION_ARCHITECTURE.md','docs/DEVELOPMENT_WORKFLOW.md','docs/TEST_MATRIX.md','docs/RELEASE_PROCESS.md'])
 return {p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in sorted(set(paths))}
summary={'schema':'llm_pda_task_0025_independent_offline_qa_v1','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':[],'tier1':'FAIL','reuse':'None; all commands newly executed'}
try:
 before=fingerprint();write('candidate_fingerprints_before.json',before)
 anchorbytes=ANCHOR.read_bytes();anchor=json.loads(anchorbytes)
 digest=sha(json.dumps(anchor,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())
 assert digest==EXPECTED
 approval={'task_id':'TASK-0025','task_revision':'xr-task-01-r2-minimal-foundation','trust_design_revision':'xr-task-01-r2-minimal-foundation','source_commit':'f34eecfd766dad50f2775a24645e18f7e5e0e1f0','researcher_approval_reference':'2026-10-02-owner-43a4b17f-minimal-task1-dependency-request'}
 assert all(anchor[k]==v for k,v in approval.items())
 manifest=ROOT/'docs/tasks/active/TASK-0025-xr-task-01-app-foundation.md'
 candidate=qa_harness.parse_pre_qa_manifest(manifest)
 assert candidate['obligations']==anchor['obligations'] and len(anchor['obligations'])==20
 handoff=json.loads((ROOT/'docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/orchestrator_pre_qa_ready.json').read_text())
 assert handoff['result']=='PRE_QA_READY' and handoff['approved_anchor_digest']==EXPECTED and handoff['approval_tuple']==approval
 protected=['AGENTS.md','docs/XR_WEBXR_GOVERNANCE.md','PROJECT_RULES.md','docs/DEVELOPMENT_WORKFLOW.md','docs/TEST_MATRIX.md','docs/RELEASE_PROCESS.md','extension','scenes','scenarios','conditions','tools/qa','tools/memory']
 assert not git('diff',BASE,'--',*protected)
 prior_tests=[n for n in git('ls-tree','-r','--name-only',BASE,'tests').decode().splitlines() if n.endswith('.py')]
 assert not git('diff',BASE,'--',*prior_tests)
 observed_source=Path('D:/ov/kit-app-template/source/apps/llmpda.sim.kit').read_bytes();observed_built=(KIT/'apps/llmpda.sim.kit').read_bytes()
 assert observed_source==observed_built and sha(observed_source)=='30c0bff301d86ac888cc540a9ed7508334f089330632591666517994a5409da0'
 normalized=observed_source.replace(b'\r\n',b'\n').replace(b'[settings.app.exts]\nfolders.',b'[settings.app.exts.folders]\n',1)
 assert normalized==(ROOT/'apps/llmpda.sim.kit').read_bytes()
 external={'source_path':'D:/ov/kit-app-template/source/apps/llmpda.sim.kit','built_path':str(KIT/'apps/llmpda.sim.kit'),'raw_sha256':sha(observed_source)}
 cache=[]
 for name in ['exts','extscache','kit/exts','kit/extscore']:
  cache.extend({'path':str(p),'name':p.name} for p in (KIT/name).glob('*') if p.is_dir() and p.name.startswith('omni.kit.xr'))
 write('independent_scope_proof.json',{'anchor_canonical_sha256':digest,'approval_tuple':approval,'obligations_exact_match':True,'obligation_count':20,'protected_paths':protected,'all_prior_tests_unchanged':True,'protected_diff_empty':True,'observed_external_app':external,'base_normalization_exact_match':True,'xr_local_packages':cache,'branch':git('branch','--show-current').decode().strip(),'candidate_commit':git('rev-parse','HEAD').decode().strip()})
 commands=[('pre_qa',['tools/qa/qa_harness.py','pre-qa',str(manifest),'--root',str(ROOT),'--approved-anchor',str(ANCHOR),'--expected-anchor-digest',EXPECTED]),('application_validation',['tools/validate_applications.py']),('xr_foundation_tests',['-m','unittest','discover','-s','tests','-p','test_xr_application_foundation.py','-v']),('project_validation',['tools/validate_project.py']),('usd_validation',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('full_unit_regression',['-m','unittest','discover','-s','tests','-v']),('extension_build',['tools/build_extension.py']),('desktop_dry_run',['tools/launch_simulator.py','--kit-root',str(KIT),'--dry-run']),('xr_dry_run',['tools/launch_simulator.py','--kit-root',str(KIT),'--mode','xr','--dry-run'])]
 for name,args in commands:
  p=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True);log=OUT/(name+'.log');log.write_bytes(p.stdout+p.stderr)
  summary['results'].append({'name':name,'argv':[sys.executable,*args],'exit_code':p.returncode,'log':log.relative_to(ROOT).as_posix(),'log_sha256':sha(log.read_bytes())});write('offline_summary.json',summary)
  print(name,'exit='+str(p.returncode),flush=True);assert p.returncode==0,name+' failed'
  if name=='pre_qa':
   result=json.loads(p.stdout);assert result['result']=='PRE_QA_READY';write('pre_qa_independent.json',result)
  if name=='xr_foundation_tests':assert re.search(rb'Ran 17 tests',p.stdout+p.stderr)
  if name=='full_unit_regression':assert re.search(rb'Ran 347 tests',p.stdout+p.stderr)
 after=fingerprint();write('candidate_fingerprints_after_offline.json',after);assert before==after;assert anchorbytes==ANCHOR.read_bytes()
 summary.update(tier1='PASS',candidate_stable=True,normal_extension_zip_sha256=sha((ROOT/'dist/llm_pda.simulator-0.8.0.zip').read_bytes()))
except Exception as exc:
 import traceback
 summary['failure']=str(exc);(OUT/'offline_failure.log').write_text(traceback.format_exc(),encoding='utf-8');print('FAIL '+str(exc),flush=True)
summary['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();write('offline_summary.json',summary);print('TIER1 '+summary['tier1'],flush=True)
sys.exit(0 if summary['tier1']=='PASS' else 1)



