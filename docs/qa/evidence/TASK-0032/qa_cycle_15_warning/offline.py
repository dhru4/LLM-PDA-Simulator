"""Independent focused warning repair admission; no runtime launch."""
import sys,json,hashlib,subprocess,time,os,copy,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent;E=OUT.parent
sys.path.insert(0,str(ROOT));from tools.qa import qa_harness as q
PYTHON=Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
NODE=Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
WS='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle'
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
EXPECTED='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
WARNING_ANCHOR=ANCHOR.with_name('task32-cycle15-warning-anchor.json')
WARNING_EXPECTED='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
CHECKPOINT=E/'implementation/repair_15/native_warning/final02/checkpoint-after.json'
CHECKPOINT_SHA='db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,text=True).strip()
def facts():return {str(p):{'sha256':sha(p),'version':subprocess.check_output([str(p),'--version'],text=True).strip()} for p in (PYTHON,NODE)}
def snapshot():
 assert sha(CHECKPOINT)==CHECKPOINT_SHA
 files=read(CHECKPOINT)['files'];current={p:sha(ROOT/p) for p in files}
 return {'count':len(files),'sha256':current,'mismatches':[p for p,h in current.items() if h!=files[p]['sha256']]}
def preservation():
 baseline=read(E/'orchestrator/baseline_before_task7.json');scope=read(E/'orchestrator/approved_scope_cycle15_warning.json');failures=[];counts={}
 for group in ('tracked_baseline','preexisting_untracked'):
  files={p:h for p,h in baseline[group].items() if p not in scope['modified']};counts[group]=len(files)
  failures += [p for p,h in files.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
 prior=read(ROOT/'docs/qa/evidence/TASK-0031/orchestrator/manual_acceptance_20261007/acceptance.json')['prior_evidence_files'];counts['accepted_task6_raw']=len(prior)
 failures += [p for p,h in prior.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
 failures += ['ref:'+r for r,h in baseline['refs'].items() if git('rev-parse',r)!=h]
 if git('rev-parse','HEAD')!=baseline['accepted_baseline'] or git('branch','--show-current')!=baseline['branch']:failures.append('branch/head')
 if git('diff','--cached','--name-only'):failures.append('index')
 return {'counts':counts,'failures':failures}
def main():
 source=snapshot();assert source['count']==54 and not source['mismatches'];save('source_before.json',source)
 pins={'orchestrator/approved_scope_cycle15_warning.json':'3800866071c8089f1cb7ae0151f1ffde568af6643da781a12f5f31636ff01b9e','orchestrator/warning_pre_qa_obligations.json':'40d195000b2c8fc0591e83f43f62f50aede95a147c8eef7be810a5ea77ebda2d','orchestrator/run_pre_qa_cycle15_warning.py':'08ba365721d7b873ccabdedfbacc9d325c829bfcc977204408324ef8eba22c16','research/repair_15/native_warning_view_design.md':'25ae0f33c72f0a4399e514cf2979ff1722ea73e341c1a3576aff8d5d682c24b8','research/repair_15/native_meta_audio_check_design.md':'0e27523b93e6a4c03c9b67596ee5eb18a04d1579ac377f6a68d805e346bc3051','orchestrator/pre_qa_23_native_warning_ready.json':'ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'}
 assert all(sha(E/p)==h for p,h in pins.items());save('authority_pins.json',pins)
 assert q.sha256_json(read(ANCHOR))==EXPECTED and q.sha256_json(read(WARNING_ANCHOR))==WARNING_EXPECTED
 scope=read(E/'orchestrator/approved_scope_cycle15_warning.json');assert set(source['sha256'])==set(scope['modified']+scope['added'])
 prior=read(E/'implementation/repair_14/checkpoint-after.json')['files'];changed=[p for p,h in source['sha256'].items() if p not in prior or h!=prior[p]['sha256']];assert set(changed)==set(scope['warning_repair_paths']);save('source_delta.json',{'changed':changed,'unaffected':47})
 hist=read(E/'qa_cycle_15/history_before.json');hist['qa_cycle_15']={'count':96,'seal_sha256':'b572b460314ce6d05039abf9b10e4a802c9c833eda7dd062d02ba61bb8352307'}
 for name,r in hist.items():
  sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
  assert sha(E/name/sn)==r['seal_sha256'] and all(sha(E/name/p)==h for p,h in read(E/name/sn).items())
 save('history_before.json',hist);pres=preservation();save('preservation_before.json',pres);assert not pres['failures']
 runtime=facts();save('runtime_before.json',runtime);assert runtime==read(E/'qa_cycle_15/runtime_before.json')
 cp=q.load_checkpoint(E/'qa_cycle_15/phase_checkpoint_final.json');comparisons=[];fps={};ids=('T32-javascript','T32-project','T32-usd','T32-unittest','T32-build')
 for row in cp['checks']:
  if row['check_id'] in ids:
   old=row['fingerprint_facts'];now=q.fingerprint(ROOT,[r['path'] for r in old['files']],old['metadata']);comparisons.append({'check_id':row['check_id'],'comparison':q.compare_fingerprints(old,now)});fps[row['check_id']]=now['digest']
 impact=q.repair_impact(changed,cp,cp['map'],current_fingerprints=fps,changed_dependencies=['native_warning_renderer','warning_scope_addendum'])
 js=next(r for r in cp['checks'] if r['check_id']=='T32-javascript');assert next(x for x in comparisons if x['check_id']=='T32-javascript')['comparison']['result']=='REUSE';assert next(x for x in impact['checks'] if x['check_id']=='T32-javascript')['action']=='REUSE'
 js['provenance']=q.make_reuse_evidence(check_id='T32-javascript',source_task='TASK-0032',source_cycle=14,source_commit=js['origin']['commit'],current_candidate=CHECKPOINT_SHA,fingerprint_facts=js['fingerprint_facts'],dependency_facts=js['dependency_facts'],reason='Exact53JS/source/Node fingerprints; seven native repair paths only; additive warning obligations have no JS target and original authority unchanged')
 js.update(status='PASS_REUSED',valid=True)
 for row in cp['checks']:
  if row['check_id']!='T32-javascript':row.pop('provenance',None);row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Native warning repair; affected checks fresh; runtime held for frozen helper release')
 save('reuse_decision.json',{'comparisons':comparisons,'impact':impact,'javascript53_reused':True,'fresh':'focused32 and required four Python commands; no full runtime battery','original_anchor_unchanged':True,'supplemental_anchor_native_only':True})
 os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=WS
 g=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED);w=q.run_pre_qa_gate(ROOT,read(E/'orchestrator/warning_pre_qa_obligations.json'),approved_anchor=WARNING_ANCHOR,expected_anchor_digest=WARNING_EXPECTED);save('pre_qa_independent.json',{'original':g,'warning':w});assert g['result']==w['result']=='PRE_QA_READY';assert len(g['evidence'])==105 and len(w['evidence'])==13
 print('Independent READY105+13; source54/7delta/47same; prior1777 preserved;53JS PASS_REUSED.',flush=True)
 commands=[('focused',[str(PYTHON),'-m','unittest','discover','-s','tests','-p','test_xr_warning_view.py','-v']),('composition',[str(PYTHON),'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v']),('project',[str(PYTHON),'tools/validate_project.py']),('usd',[str(PYTHON),'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[str(PYTHON),'-m','unittest','discover','-s','tests','-v']),('build',[str(PYTHON),'tools/build_extension.py'])]
 results=[]
 for name,command in commands:
  start=time.time()
  with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:r=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
  results.append({'name':name,'argv':command,'exit':r.returncode,'seconds':time.time()-start,'log':name+'.log'});save('offline_results.json',results);print(name,r.returncode,flush=True)
  if r.returncode:return 1
 save('runtime_after_offline.json',facts());assert facts()==runtime;final=snapshot();assert final==source;save('source_after_offline.json',final)
 for name in ('project','usd','unittest','build'):
  row=next(r for r in cp['checks'] if r['check_id']=='T32-'+name)
  paths=sorted(set([x['path'] for x in row['fingerprint_facts']['files']]+list(source['sha256'])+[str(Path(__file__).relative_to(ROOT)).replace('\\','/')]))
  meta={'runtime':runtime,'source_checkpoint':CHECKPOINT_SHA,'authority':pins,'command':next(r for r in results if r['name']==name)};fp=q.fingerprint(ROOT,paths,meta)
  row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':15,'commit':git('rev-parse','HEAD')},candidate=source,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=meta,evidence={name+'.log':sha(OUT/(name+'.log'))});row.pop('fingerprint',None)
 cp.update(state='OFFLINE_READY_RUNTIME_HOLD',verdict=None,classification=None,cycle=15,overall_qa_complete=False,same_cycle_resume=True)
 assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',cp)
 save('offline_ready.json',{'READY118':True,'source54_exact':True,'prior1777_exact':True,'javascript53_PASS_REUSED':True,'fresh_commands':len(results),'runtime_started':False,'credentials_minted':False,'hold':'Root frozen helper_r2/recipe release required'})
 print('OFFLINE READY; native/browser/audio remain HELD.',flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
