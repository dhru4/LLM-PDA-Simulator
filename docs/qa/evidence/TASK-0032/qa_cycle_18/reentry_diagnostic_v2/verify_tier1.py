"""Independent bounded offline validation; never launches native/browser or credentials."""
import os,sys,json,time,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source_expectations_diag as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
def save(n,v):(HERE/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def run(name,argv,seconds):
 start=time.time();result={'argv':argv,'timeout_seconds':seconds,'started_utc_epoch':start,'runtime_before':o.facts()}
 with (HERE/(name+'.log')).open('xb') as log:
  try:r=subprocess.run(argv,cwd=o.ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=seconds,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','XR_GATEWAY_WEBSOCKETS_PATH':o.WS});result['exit']=r.returncode
  except subprocess.TimeoutExpired:result.update(exit=None,timed_out=True)
 result.update(elapsed_s=time.time()-start,runtime_after=o.facts());save(name+'.json',result)
 print(json.dumps({'phase':name,'exit':result['exit'],'elapsed_s':result['elapsed_s']}),flush=True)
 assert result['exit']==0 and result['runtime_before']==result['runtime_after'],name
def main():
 source=o.snapshot();assert not source['mismatches']
 assert q.sha256_json(o.read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
 assert q.sha256_json(o.read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
 gate=o.E/'orchestrator/pre_qa_29_reentry_diagnostic_ready.json'
 assert o.sha(gate)=='8ba50ded9738abe069fac6ec213db31777d25eaefc7712d9fb57d2b7c3fa1d61'
 g=o.read(gate);assert g['result']=='PRE_QA_READY' and not g['failed_required_ids'] and len(g['evidence'])==118 and g['checkpoint_sha256']==o.CHECKPOINT_SHA
 assert set(g['approved_changed_paths'])==set(o.DELTA)
 profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'))
 assert profile==o.read(HERE/'current_profile.json')
 preservation=o.preservation();assert not preservation['failures']
 save('independent_admission.json',{'source':source,'gate_sha256':o.sha(gate),'anchors':{'original':o.EXPECTED,'warning':o.WARNING_EXPECTED},'profile':profile,'preservation':preservation,'runtime':o.facts(),'runtime_authorized':False})
 run('helper_console',[str(o.NODE),'--test',str(HERE/'test_console_capture.mjs')],30)
 run('helper_cleanup',[str(o.PYTHON),'-m','unittest','discover','-s',str(HERE),'-p','test_cleanup_steps.py','-v'],30)
 cases=sorted(o.ROOT.glob('clients/xr_gateway/tests/*.test.mjs'))+sorted(o.ROOT.glob('clients/xr_participant/tests/*.test.mjs'))
 run('javascript',[str(o.NODE),'--test','--test-reporter=tap',*[str(p) for p in cases]],120)
 run('composition',[str(o.PYTHON),'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v'],90)
 run('unittest',[str(o.PYTHON),'-m','unittest','discover','-s','tests','-v'],360)
 after=o.snapshot();assert after==source
 save('source_after_tier1.json',after)
if __name__=='__main__':main()
