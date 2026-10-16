"""One supported public connected-runtime identity query, no controls."""
from datetime import datetime, timezone
from pathlib import Path
import json,re,subprocess,time
CLI='C:/Users/Dhru/.metavr/bin/metavr.exe'
def collect_identity(out):
    out=Path(out);start=time.monotonic();argv=[CLI,'xrsim','runtime','status','--json','--timeout','3']
    result={'argv':argv,'utc_begin':datetime.now(timezone.utc).isoformat(),'expected_device':'Meta VR Glasses','verified':False}
    try:
        list_argv=[CLI,'xrsim','--format','json','--timeout','3','runtime','list']
        listing=subprocess.run(list_argv,capture_output=True,text=True,timeout=8,creationflags=subprocess.CREATE_NO_WINDOW)
        result['runtime_list']={'argv':list_argv,'utc_end':datetime.now(timezone.utc).isoformat(),'exit':listing.returncode,'stdout':listing.stdout,'stderr':listing.stderr}
        if listing.returncode!=0:raise RuntimeError('Public runtime list query failed')
        listed=json.loads(listing.stdout)
        if not isinstance(listed,list) or len(listed)!=1:raise RuntimeError('Sole runtime endpoint not established')
        endpoint=listed[0].get('endpoint_uri');match=re.fullmatch(r'(?:\[::1\]|127\.0\.0\.1|localhost):([0-9]{1,5})',endpoint or '')
        if match is None or not 0<int(match.group(1))<=65535:raise RuntimeError('Public endpoint is not an exact loopback port')
        port=int(match.group(1));result['selected_endpoint']=endpoint
        argv=[CLI,'xrsim','--runtime-addr',endpoint,'--format','json','--timeout','3','runtime','status'];result['argv']=argv
        p=subprocess.run(argv,capture_output=True,text=True,timeout=8,creationflags=subprocess.CREATE_NO_WINDOW)
        result.update(exit=p.returncode,stdout=p.stdout,stderr=p.stderr)
        if p.returncode==0:
            data=json.loads(p.stdout);result['data']=data
            result['verified']=data.get('device',{}).get('name')=='Meta VR Glasses' and data.get('device_error') is None
        kit_pid=json.loads((out/'wrapper.json').read_text())['kit_pid']
        owner_pid=json.loads((out/'launch.json').read_text())['owner_frontend_identity']['ProcessId']
        if type(owner_pid) is not int or owner_pid<=0:raise RuntimeError('Frozen owner PID unavailable')
        if type(kit_pid) is not int or kit_pid<=0:raise RuntimeError('Recorded Kit PID unavailable')
        code=("$taskPorts=@("+str(port)+",33794); $taskIds=@("+str(kit_pid)+","+str(owner_pid)+"); "
              "$taskSockets=@(Get-NetTCPConnection -ErrorAction Stop | Where-Object {$_.LocalPort -in $taskPorts} | Select-Object LocalAddress,LocalPort,State,OwningProcess); "
              "$taskProcesses=@(Get-CimInstance Win32_Process | Where-Object {$_.ProcessId -in $taskIds} | Select-Object ProcessId,Name,ExecutablePath,@{N='CreationDate';E={$_.CreationDate.ToString('o')}}); "
              "@{sockets=$taskSockets;processes=$taskProcesses} | ConvertTo-Json -Depth 5 -Compress")
        query=subprocess.run(['powershell','-NoProfile','-Command',code],capture_output=True,text=True,timeout=8,creationflags=subprocess.CREATE_NO_WINDOW)
        result['socket_query']={'utc_end':datetime.now(timezone.utc).isoformat(),'exit':query.returncode,'stdout':query.stdout,'stderr':query.stderr,'ports':[port,33794],'process_ids':[kit_pid,owner_pid],'correlation':'UNKNOWN_PENDING_INDEPENDENT_BIRTH_COMPARISON'}
        if query.returncode==0:result['socket_query']['data']=json.loads(query.stdout)
    except Exception as exc:
        result['error']={'type':type(exc).__name__,'message':str(exc)}
        if isinstance(exc,subprocess.TimeoutExpired):
            result['error']['partial_stdout']=exc.stdout.decode(errors='replace') if isinstance(exc.stdout,bytes) else exc.stdout
            result['error']['partial_stderr']=exc.stderr.decode(errors='replace') if isinstance(exc.stderr,bytes) else exc.stderr
    finally:
        result.update(duration=time.monotonic()-start,utc_end=datetime.now(timezone.utc).isoformat())
        (out/'meta_device_identity.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
