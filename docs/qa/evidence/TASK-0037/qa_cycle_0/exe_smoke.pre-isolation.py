"""Finite exact-candidate EXE smoke. Normal UI owns Start/Stop/X; no injection/kill."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time
import psutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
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
    assert not (PRIVATE/'runs/launcher.lease.json').exists()
    out=HERE/'exe-smoke';out.mkdir(exist_ok=False)
    profile=PRIVATE/'launcher.profile.json';profile_hash=sha(profile)
    diagnostic=PRIVATE/('qa-task37-exe-'+str(time.time_ns())+'.json')
    assert not diagnostic.exists()
    command=[str(EXE),'--profile',str(profile),'--diagnostic-output',str(diagnostic),'--qa-stop-after-seconds','600']
    with (out/'console.log').open('xb') as console:
        child=subprocess.Popen(command,cwd=ROOT,stdout=console,stderr=subprocess.STDOUT)
        metadata={'exe_sha256':sha(EXE),'pid':child.pid,'started':time.time(),'diagnostic_path':str(diagnostic),'profile_sha256_before':profile_hash,'qa_stop_seconds':600}
        (out/'launch.json').write_text(json.dumps(metadata,indent=2)+'\n')
        previous=None
        with (out/'observations.jsonl').open('x') as log:
            for _ in range(1440):
                family=[]
                try:
                    family=[{'pid':p.pid,'name':p.name()} for p in psutil.Process(child.pid).children(recursive=True)]
                except psutil.NoSuchProcess:pass
                row={'exe_exit':child.poll(),'family':family,'listeners':[{'pid':c.pid,'port':c.laddr.port} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)],'lease_present':(PRIVATE/'runs/launcher.lease.json').exists()}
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
        (out/'final.json').write_text(json.dumps({'at':time.time(),'exe_exit':child.poll(),'profile_unchanged':sha(profile)==profile_hash,'candidate_unchanged':sha(EXE)==metadata['exe_sha256'],'last_observation':previous},indent=2)+'\n')
        print('EXE_SMOKE_OBSERVATION_FINISHED',flush=True)
if __name__=='__main__':main()
