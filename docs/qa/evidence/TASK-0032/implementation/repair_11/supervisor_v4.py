"""One isolated observation after Root approval; typed identities and direct exit receipt."""
from dataclasses import asdict, dataclass
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]

@dataclass(frozen=True)
class Identity:
    pid:int
    parent:int
    creation_ticks:str
    exe:str

@dataclass
class Observation:
    rows:list
    complete:bool

class Inventory:
    """Finite, sanitized metadata observations; UNKNOWN is never ownership."""
    def __init__(self):self.complete=True;self.events=[];self.count=0
    def gap(self,role,reason,row=None):
        assert role in ('root','owned','discovery','cleanup','final')
        assert reason in ('json','bound','schema','pid','creation','exe','query','hash','cleanup')
        row=row if type(row) is dict else {}
        ticks=row.get('creation_ticks');pid=row.get('pid')
        self.complete=False;self.count=min(65535,self.count+1)
        event=dict(role=role,reason=reason,pid=pid if type(pid) is int and 0<pid<=4294967295 else None,
                   creation_present=ticks is not None,creation_valid=valid_ticks(ticks),
                   exe_present=type(row.get('exe')) is str and bool(row['exe']))
        if len(self.events)<16:self.events.append(event)
    def snapshot(self):return dict(inventory_complete=self.complete,gap_count=self.count,events=[dict(row) for row in self.events])

def valid_ticks(value):
    return type(value) is str and value.isascii() and value.isdecimal() and len(value)==18

def normalize(raw,role,inventory):
    """Retain known rows alongside bounded UNKNOWN facts, never coercing identities."""
    if type(raw) is not str or len(raw.encode('utf-8'))>65536:
        inventory.gap(role,'bound');return Observation([],False)
    try:value=json.loads(raw) if raw.strip() else []
    except (ValueError,TypeError):inventory.gap(role,'json');return Observation([],False)
    rows=value if type(value) is list else [value]
    if len(rows)>256:inventory.gap(role,'bound');return Observation([],False)
    result=[];complete=True
    for row in rows:
        reason=None
        if type(row) is not dict or set(row)!={'pid','parent','creation_ticks','exe'}:reason='schema'
        elif type(row['pid']) is not int or not 0<row['pid']<=4294967295 or type(row['parent']) is not int or not 0<=row['parent']<=4294967295:reason='pid'
        elif not valid_ticks(row['creation_ticks']):reason='creation'
        elif type(row['exe']) is not str or not row['exe']:reason='exe'
        if reason:inventory.gap(role,reason,row);complete=False
        else:result.append(Identity(**row))
    return Observation(result,complete)

def powershell(command):
    r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True,timeout=10,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:raise RuntimeError('identity_query')
    return r.stdout

def query(field,pids,role,inventory):
    assert field in ('ProcessId','ParentProcessId') and all(type(p) is int and p>0 for p in pids)
    if not pids:return Observation([],True)
    clause=' OR '.join(field+'='+str(p) for p in pids)
    command="@(Get-CimInstance Win32_Process -Filter '"+clause+"' | ForEach-Object { [pscustomobject]@{ pid=[int]$_.ProcessId; parent=[int]$_.ParentProcessId; creation_ticks=$_.CreationDate.ToUniversalTime().Ticks.ToString(); exe=$_.ExecutablePath } }) | ConvertTo-Json -Compress"
    try:return normalize(powershell(command),role,inventory)
    except Exception:
        inventory.gap(role,'query');return Observation([],False)

def is_same(expected,current):
    return expected==current

def eligible_child(child,parents):
    parent=parents.get(child.parent)
    return parent is not None and int(child.creation_ticks)>=int(parent.creation_ticks)

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
    return h.hexdigest()

def stop_owned(identity,expected_hash):
    # Capture Process.Handle BEFORE rechecking CIM identity; Kill uses that handle.
    exe=identity.exe.replace("'","''")
    command=("$ErrorActionPreference='Stop'; $p=Get-Process -Id "+str(identity.pid)+"; $null=$p.Handle; "
        "$i=Get-CimInstance Win32_Process -Filter 'ProcessId="+str(identity.pid)+"'; "
        "if ($null -eq $i -or $i.CreationDate.ToUniversalTime().Ticks.ToString() -ne '"+identity.creation_ticks+"' -or "
        "$i.ExecutablePath -ne '"+exe+"' -or (Get-FileHash -LiteralPath $i.ExecutablePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne '"+expected_hash+"') {throw 'identity_mismatch'}; "
        "$p.Kill(); if (-not $p.WaitForExit(10000)) {throw 'owned_exit_timeout'}")
    powershell(command)

def monitor(proc,owned,hashes,deadline,save,inventory,query_fn=query,stop_fn=stop_owned,clock=time.monotonic,sleep=time.sleep):
    """Keep Popen alive; always record its actual exit and clean retained descendants."""
    timed_out=False;error=None;cleanup=[]
    try:
        while proc.poll() is None:
            if clock()>=deadline:timed_out=True;break
            current={row.pid:row for row in query_fn('ProcessId',list(owned),'owned',inventory).rows}
            parents={pid:row for pid,row in owned.items() if is_same(row,current.get(pid))}
            for child in query_fn('ParentProcessId',list(parents),'discovery',inventory).rows:
                if child.pid not in owned and eligible_child(child,parents):
                    try:digest=sha(child.exe)
                    except Exception:
                        inventory.gap('discovery','hash',asdict(child));continue
                    owned[child.pid]=child;hashes[child.pid]=digest
                    save('child-'+str(child.pid)+'.json',dict(identity=asdict(child),exe_sha256=digest))
            sleep(0.2)
    except BaseException as caught:error=type(caught).__name__
    finally:
        # Root is known to Popen independently of CIM serialization.
        natural_exit=proc.poll() is not None
        if not natural_exit:
            proc.kill();cleanup.append(dict(pid=proc.pid,action='owned_popen_kill'))
        exit_code=proc.wait(timeout=15)
        save('root-exit.json',dict(actual_exit_code=exit_code,natural_exit=natural_exit))
        cleanup_errors=[]
        for pid,row in reversed(list(owned.items())):
            if pid==proc.pid:continue
            try:
                observation=query_fn('ProcessId',[pid],'cleanup',inventory);current=observation.rows
                if not current:
                    cleanup.append(dict(pid=pid,action='already_exited' if observation.complete else 'unknown_not_touched'));continue
                if len(current)!=1 or not is_same(row,current[0]):
                    cleanup.append(dict(pid=pid,action='identity_changed_not_touched'));continue
                stop_fn(row,hashes[pid]);cleanup.append(dict(pid=pid,action='owned_child_terminated'))
            except BaseException:
                cleanup_errors.append(dict(pid=pid,reason='cleanup_failed'));inventory.gap('cleanup','cleanup',asdict(row))
        try:
            final=query_fn('ProcessId',list(owned),'final',inventory)
            remaining=[asdict(row) for row in final.rows if row==owned.get(row.pid)] if final.complete else None
        except BaseException as caught:
            remaining=None;cleanup_errors.append(dict(pid=None,reason='final_inventory_failed'));inventory.gap('final','query')
        receipt=dict(actual_exit_code=exit_code,natural_exit=natural_exit,timed_out=timed_out,supervisor_error=error,cleanup=cleanup,cleanup_errors=cleanup_errors,remaining_owned=remaining,inventory=inventory.snapshot())
        save('process-outcome.json',receipt)
    return receipt

def main():
    # This entry point must not be invoked until Root approves the frozen v3 recipe.
    spec=importlib.util.spec_from_file_location('v2_preservation_only',HERE/'run_probe_v2.py')
    prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
    preserved=prior.verify()
    seal=HERE/'execution-sealed-hashes.json'
    assert sha(seal)=='1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757'
    for name,digest in json.loads(seal.read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest,name
    v3_seal=HERE/'probe-v3-execution-seal.json'
    assert sha(v3_seal)=='4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d'
    for name,digest in json.loads(v3_seal.read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest,name
    assert sha(HERE/'probe-v3-execution-addendum.md')=='7b19703e69d7bb1cc5f5d4aad9d13e3656e8aed0a314ba91b3fa2b0b1960b311'
    frozen=json.loads((HERE/'probe-v4-freeze.json').read_text(encoding='utf-8'))
    for name,digest in frozen['files'].items():assert sha(HERE/name)==digest,name
    recipe=json.loads((HERE/'probe-v4-launch-recipe.json').read_text(encoding='utf-8'))
    run=HERE/'probe_v4';portable=ROOT/'logs/xr-task7-repair11-settings-probe-v4/portable'
    assert not run.exists() and not portable.exists()
    before=prior.runtime();protected={p:sha(p) for p in (ROOT/'apps/kit1103/llmpda.sim.xr.kit',ROOT/'apps/kit1103/llmpda.sim.kit')}
    run.mkdir();(run/'native').mkdir()
    def save(name,value):
        with (run/name).open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2)
    save('before.json',dict(runtime=before,preservation=preserved,supervisor_sha256=sha(__file__)))
    env=os.environ.copy()
    for name in recipe['child_environment_remove_names']:env.pop(name,None)
    startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
    began=time.monotonic();owned={};hashes={};proc=None;outcome=None
    exe_hash=sha(recipe['argv'][0])
    try:
        with (run/'stdout.log').open('xb') as stdout,(run/'stderr.log').open('xb') as stderr:
            proc=subprocess.Popen(recipe['argv'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,startupinfo=startup)
            # Save PID immediately, before any optional identity conversion can fail.
            save('launch-pid.json',dict(pid=proc.pid,argv=recipe['argv'],executable_sha256=exe_hash,launch_utc_ns=time.time_ns()))
            inventory=Inventory();observation=query('ProcessId',[proc.pid],'root',inventory);rows=observation.rows
            if len(rows)==1 and Path(rows[0].exe).resolve()==Path(recipe['argv'][0]).resolve():
                root=rows[0];owned[root.pid]=root;hashes[root.pid]=exe_hash
                save('launch-identity.json',dict(identity=asdict(root),executable_sha256=exe_hash))
            else:
                inventory.gap('root','schema');save('launch-identity-unknown.json',inventory.snapshot())
            outcome=monitor(proc,owned,hashes,began+240,save,inventory)
    finally:
        if proc is not None and outcome is None:
            # Failure before monitor still retains direct root ownership and exit status.
            natural_exit=proc.poll() is not None
            if not natural_exit:proc.kill()
            save('early-process-outcome.json',dict(actual_exit_code=proc.wait(timeout=15),natural_exit=natural_exit,identity_table=list(owned),early_supervisor_failure=True))
        after=prior.runtime();final=prior.verify()
        assert after==before and all(sha(p)==digest for p,digest in protected.items())
        save('preservation-after.json',dict(runtime_unchanged=True,preservation=final,protected_unchanged=True))
    return 0 if outcome and outcome['actual_exit_code']==0 and outcome['remaining_owned']==[] and outcome['inventory']['inventory_complete'] and not outcome['cleanup_errors'] and not outcome['supervisor_error'] else 1

if __name__=='__main__':raise SystemExit(main())
