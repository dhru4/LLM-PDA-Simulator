"""Finite exact-candidate EXE smoke. Normal UI owns Start/Stop/X; no injection/kill."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time
import psutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'tools'))
from xr_demo_runtime import private_acl, physical_path
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
EXE=ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert sha(EXE)=='4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e'
    approval=json.loads(Path(sys.argv[1]).read_text())
    assert approval['approved'] is True
    assert approval['files']['exe_smoke.py']==sha(Path(__file__))
    assert json.loads((HERE/'pre-qa-independent.json').read_text())['result']=='PRE_QA_READY'
    checks=json.loads((HERE/'offline-results.json').read_text())
    assert len(checks)==8 and all(x['exit_code']==0 for x in checks)
    assert not [c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
    out=HERE/'exe-smoke';out.mkdir(exist_ok=False)
    original_profile=PRIVATE/'launcher.profile.json';profile_hash=sha(original_profile)
    original=json.loads(original_profile.read_text())
    old_runs=Path(original['run_root'])
    lease=old_runs/'launcher.lease.json'
    assert sha(lease)=='e2866fb84a663c820da6eddc11d42fbed9f4ee275289bab130642f276a986e43'
    prior_run=old_runs/'5bb1fb177aecf12ff186c658d0194043'
    prior_hashes={p.name:sha(p) for p in prior_run.iterdir() if p.is_file()}
    physical_path(PRIVATE,directory=True);private_acl(PRIVATE)
    isolated=PRIVATE/('qa-task37-cycle0-'+str(time.time_ns()));isolated.mkdir(exist_ok=False)
    private_acl(isolated)
    run_root=isolated/'runs';run_root.mkdir(exist_ok=False);private_acl(run_root)
    candidate=dict(original,run_root=str(run_root))
    assert {k for k in candidate if candidate[k]!=original[k]}=={'run_root'}
    profile=isolated/'launcher.profile.json'
    with profile.open('x',encoding='utf8') as f:json.dump(candidate,f,indent=2)
    private_acl(profile)
    assert json.loads(profile.read_text())==candidate
    diagnostic=isolated/'gui-diagnostic.json'
    assert not diagnostic.exists()
    command=[str(EXE),'--profile',str(profile),'--diagnostic-output',str(diagnostic),'--qa-stop-after-seconds','600']
    with (out/'console.log').open('xb') as console:
        child=subprocess.Popen(command,cwd=ROOT,stdout=console,stderr=subprocess.STDOUT)
        metadata={'exe_sha256':sha(EXE),'pid':child.pid,'started':time.time(),'diagnostic_path':str(diagnostic),'profile_sha256_before':profile_hash,'qa_stop_seconds':600,'isolated_profile':str(profile),'isolated_run_root':str(run_root),'profile_differing_keys':['run_root'],'prior_lease_sha256':sha(lease),'prior_run_hashes':prior_hashes}
        (out/'launch.json').write_text(json.dumps(metadata,indent=2)+'\n')
        previous=None
        with (out/'observations.jsonl').open('x') as log:
            for _ in range(1440):
                family=[]
                try:
                    family=[{'pid':p.pid,'name':p.name()} for p in psutil.Process(child.pid).children(recursive=True)]
                except psutil.NoSuchProcess:pass
                row={'exe_exit':child.poll(),'family':family,'listeners':[{'pid':c.pid,'port':c.laddr.port} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)],'lease_present':(run_root/'launcher.lease.json').exists()}
                if diagnostic.exists():
                    raw=diagnostic.read_bytes()
                    assert len(raw)<1048576
                    row['diagnostic_sha256']=hashlib.sha256(raw).hexdigest()
                if row!=previous:log.write(json.dumps(dict(at=time.time(),**row))+'\n');log.flush();previous=row
                if child.poll() is not None:break
                time.sleep(.5)
        if diagnostic.exists():
            # Diagnostic is an explicitly secret-free bounded production receipt.
            (out/'gui-diagnostic.json').write_bytes(diagnostic.read_bytes())
        (out/'final.json').write_text(json.dumps({'at':time.time(),'exe_exit':child.poll(),'profile_unchanged':sha(original_profile)==profile_hash,'isolated_profile_unchanged':json.loads(profile.read_text())==candidate,'prior_lease_unchanged':sha(lease)==metadata['prior_lease_sha256'],'prior_run_unchanged':{p.name:sha(p) for p in prior_run.iterdir() if p.is_file()}==prior_hashes,'candidate_unchanged':sha(EXE)==metadata['exe_sha256'],'last_observation':previous},indent=2)+'\n')
        print('EXE_SMOKE_OBSERVATION_FINISHED',flush=True)
if __name__=='__main__':main()
