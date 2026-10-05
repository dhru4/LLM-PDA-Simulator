"""Task3 launcher observer. Does not change native rendering/configuration."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
import threading
from collect_meta import collect

ROOT=Path('D:/ov/LLM-PDA-Simulator')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_meta_xr_simulator as launcher
KIT=Path('D:/ov/kit-app-template/_build/windows-x86_64/release')
CLI='C:/Users/Dhru/.metavr/bin/metavr.exe'

def write(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf-8')
def inventory():
    code="Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,@{N='CreationDate';E={$_.CreationDate.ToString('o')}} | ConvertTo-Json -Depth 4 -Compress"
    p=subprocess.run(['powershell','-NoProfile','-Command',code],capture_output=True,text=True,timeout=20)
    if p.returncode: raise RuntimeError(p.stderr)
    return json.loads(p.stdout)
def main():
    assert json.loads((HERE/'tier1_summary.json').read_text())['status']=='PASS'
    run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+uuid.uuid4().hex
    out=HERE/'native_smoke'/run;out.mkdir(parents=True)
    before=inventory();write(out/'processes_before.json',before)
    owner=[r for r in before if r['ProcessId']==3308]
    assert len(owner)==1 and owner[0]['ExecutablePath'].lower()=='d:\\metaxr\\metaxrsimulator.exe' and owner[0]['CreationDate'].startswith('2026-10-02T21:16:22'),owner
    assert not any(r['Name'].lower() in ('kit.exe','omniclienthub.exe') for r in before),'Preexisting Kit/Hub: stop before launch'
    runtime=launcher.validate_inputs(KIT,launcher.DEFAULT_RUNTIME_MANIFEST,ROOT/'scenes/highway_v4_interface.json')
    command=launcher.build_command(KIT,ROOT/'scenes/highway_v4_interface.json')
    command.extend(['--/log/file='+str(out/'kit_run.log'),'--/llmpdaTask3Qa/out='+str(out),'--exec',str(HERE/'meta_smoke_probe.py')])
    env=launcher.build_child_environment(runtime)
    write(out/'launch.json',{'run_id':run,'argv':command,'environment_overrides':{k:env[k] for k in ('XR_RUNTIME_JSON','OMNICLIENT_HUB_MODE')},'utc':datetime.now(timezone.utc).isoformat()})
    write(HERE/'current_native_run.json',{'run_id':run,'out':str(out)})
    with (out/'kit_console.log').open('wb') as console:
        proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=console,stderr=subprocess.STDOUT,shell=False)
        wrapper={'run_id':run,'kit_pid':proc.pid,'termination_kind':'PENDING','forced_termination':False,'process_history':[]}
        write(out/'wrapper.json',wrapper)
        print(json.dumps({'run':run,'pid':proc.pid,'out':str(out)}),flush=True)
        start=time.monotonic();last_inventory=0;observed=set();meta_thread=None
        while proc.poll() is None and time.monotonic()-start<240:
            if time.monotonic()-last_inventory>2:
                rows=inventory();owned={proc.pid}
                for _ in range(4):owned.update(r['ProcessId'] for r in rows if r['ParentProcessId'] in owned)
                for r in rows:
                    identity=(r['ProcessId'],r['CreationDate'])
                    if r['ProcessId'] in owned and identity not in observed:
                        wrapper['process_history'].append(r);observed.add(identity)
                write(out/'wrapper.json',wrapper);last_inventory=time.monotonic()
            if meta_thread is None and (out/'native_display_ready.json').exists():
                meta_thread=threading.Thread(target=collect,args=(out,),daemon=True)
                meta_thread.start()
            evidence_path=out/'native_evidence.json'
            if evidence_path.exists():
                evidence=json.loads(evidence_path.read_text())
                quit_request=evidence.get('app_quit_request')
                if quit_request and time.monotonic()-quit_request['monotonic']>30:
                    wrapper['shutdown_timeout']=True;break
            time.sleep(0.3)
        wrapper.update(has_exited=proc.poll() is not None,process_exit_code=proc.poll(),termination_kind='NATURAL' if proc.poll() is not None else 'UNRESOLVED',elapsed_seconds=time.monotonic()-start)
        rows=inventory();write(out/'processes_after.json',rows)
        identities={(r['ProcessId'],r['CreationDate']) for r in wrapper['process_history']}
        wrapper['remaining_owned']=[r for r in rows if (r['ProcessId'],r['CreationDate']) in identities]
        wrapper['owner_meta_after']=[r for r in rows if r['ProcessId']==3308]
        wrapper['owner_meta_preserved']=wrapper['owner_meta_after']==owner
        write(out/'wrapper.json',wrapper)
        print(json.dumps({k:wrapper[k] for k in ('run_id','kit_pid','has_exited','process_exit_code','termination_kind','owner_meta_preserved')}),flush=True)
        return 0 if wrapper['has_exited'] and wrapper['process_exit_code']==0 and not wrapper['remaining_owned'] and wrapper['owner_meta_preserved'] else 1

if __name__=='__main__': raise SystemExit(main())
