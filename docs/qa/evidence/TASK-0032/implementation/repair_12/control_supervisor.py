"""Prepared only. Root must approve this exact frozen recipe before one launch."""
from dataclasses import asdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
RUN=HERE/'control_observation_01'
PRIVATE=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
OWN_PRIVATE=PRIVATE/'repair12-control-01'
KIT=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
NODE='C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
WS='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle'

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(name,value):
    text=json.dumps(value,indent=2)
    assert len(text.encode('utf-8'))<=65536
    with (RUN/name).open('x',encoding='utf-8') as stream:stream.write(text)

def checkpoint():
    path=HERE/'production/checkpoint-after.json'
    assert sha(path)=='d134d42947c2782d881ef50b371fc5b1d195b831c4f4517ae9e1e620ed8f4318'
    for name,record in json.loads(path.read_text(encoding='utf-8'))['files'].items():
        assert sha(ROOT/name)==record['sha256'] and (ROOT/name).stat().st_size==record['bytes']

def preservation():
    checkpoint()
    qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_11'
    assert sha(qa/'sealed_hashes.json')=='ab42aa64796b6662226fc5e8388085c3ab48af7230aadf1d7a943d3e51c70cff'
    for name,digest in json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8')).items():assert sha(qa/name)==digest
    previous=HERE.parent/'repair_11'
    for name,expected in {'execution-sealed-hashes.json':'1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757','probe-v3-execution-seal.json':'4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d','probe-v4-execution-seal.json':'717a74aa5e605440d800be33cd8d7304fba96a806c2c28bc70ac663868c1a011'}.items():
        assert sha(previous/name)==expected
        for path,digest in json.loads((previous/name).read_text(encoding='utf-8')).items():assert sha(ROOT/path)==digest

def stop_owned(identity,digest):
    # Same successful public held-handle recipe, using the current PowerShell 7 host.
    executable=identity.exe.replace("'","''")
    command=("$ErrorActionPreference='Stop'; $handle=Get-Process -Id "+str(identity.pid)+"; $null=$handle.Handle; "
      "$current=Get-CimInstance Win32_Process -Filter 'ProcessId="+str(identity.pid)+"'; "
      "if ($null -eq $current -or $current.CreationDate.ToUniversalTime().Ticks.ToString() -ne '"+identity.creation_ticks+"' -or "
      "$current.ExecutablePath -ne '"+executable+"' -or (Get-FileHash -LiteralPath $current.ExecutablePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne '"+digest+"') {throw 'cleanup_identity_mismatch'}; "
      "$handle.Kill(); if (-not $handle.WaitForExit(10000)) {throw 'owned_exit_timeout'}")
    subprocess.run([shutil.which('pwsh'),'-NoProfile','-NonInteractive','-Command',command],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)

def valid_acl(value):
    if type(value) is not dict or set(value)!={'current','rules'} or type(value['rules']) is not list or not 1<=len(value['rules'])<=16:return False
    allowed={value['current'],'S-1-5-18','S-1-5-32-544'}
    if type(value['current']) is not str or not value['current'].startswith('S-1-5-21-'):return False
    full_current=False
    for row in value['rules']:
        if type(row) is not dict or set(row)!={'sid','allow','rights','inherit','propagate'}:return False
        if row['allow'] is not True or row['sid'] not in allowed or row['inherit']!=3 or row['propagate']!=0:return False
        if row['sid']==value['current'] and row['rights']==2032127:full_current=True
    return full_current

def check_acl(path):
    escaped=str(path).replace("'","''")
    command=("$ErrorActionPreference='Stop'; $acl=Get-Acl -LiteralPath '"+escaped+"'; "
      "$rules=@($acl.GetAccessRules($true,$true,[System.Security.Principal.SecurityIdentifier]) | ForEach-Object { "
      "[pscustomobject]@{sid=$_.IdentityReference.Value;allow=($_.AccessControlType -eq 'Allow');rights=[int]$_.FileSystemRights;inherit=[int]$_.InheritanceFlags;propagate=[int]$_.PropagationFlags} }); "
      "[pscustomobject]@{current=[System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value;rules=$rules} | ConvertTo-Json -Depth 4 -Compress")
    r=subprocess.run([shutil.which('pwsh'),'-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True,timeout=10,creationflags=subprocess.CREATE_NO_WINDOW)
    assert r.returncode==0 and len(r.stdout.encode('utf-8'))<=8192 and valid_acl(json.loads(r.stdout))

def create_config():
    # Existing CA/key untouched; only the new private directory is owned and removed.
    assert not OWN_PRIVATE.exists()
    check_acl(PRIVATE)
    OWN_PRIVATE.mkdir()
    check_acl(OWN_PRIVATE)
    save('private-acl.json',dict(parent_validated=True,child_inherited_validated=True,acl_modified=False))
    fixture=ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
    condition=ROOT/'conditions/no_warning_control.json'
    assert sha(fixture)=='4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2'
    assert sha(condition)=='69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089'
    condition_value=json.loads(condition.read_text(encoding='utf-8'))
    control=dict(address='127.0.0.1',port=19443,authority='localhost:19443',origins=['https://localhost:19444'],
      certificate=str(PRIVATE/'xr-demo.test.pem'),private_key=str(PRIVATE/'xr-demo.test-key.pem'),
      client_id='repair12-readonly',permissions=['status','catalog'],grant=secrets.token_urlsafe(32),
      grant_expires_at=time.time()+900,lan_approved=False,protocol_version=4,
      catalog=[dict(id='control',label='No warning diagnostic',scenario=json.loads(fixture.read_text(encoding='utf-8')),
         condition=condition_value,runtime_mode='VALIDATION',warning_execution_mode='PREPARED',warning_acknowledged=True,
         context=dict(participant_id='QA32_CONTROL_12',session_id='readonly',trial_number=1,condition_id=condition_value['condition_id']))])
    interface=dict(address='127.0.0.1',port=19444,authority='localhost:19444',origin='https://localhost:19444',
       certificate=control['certificate'],private_key=control['private_key'],control_config=str(OWN_PRIVATE/'control.json'),
       enrollment_proof=secrets.token_urlsafe(32),development_enabled=False,lan_approved=False,
       media=dict(perEyeWidth=1024,perEyeHeight=1024,deviceFrameRate=72,maxStreamingBitrateKbps=20000))
    # The strict config requires this unused field; no proof file, bootstrap or enrollment occurs.
    for name,value in (('control.json',control),('interface.json',interface)):
        with (OWN_PRIVATE/name).open('x',encoding='utf-8') as stream:json.dump(value,stream)
    control.clear();interface.clear()
    save('private-fingerprints.json',{name:sha(OWN_PRIVATE/name) for name in ('control.json','interface.json')})

def main():
    preservation()
    frozen=json.loads((HERE/'control-freeze.json').read_text(encoding='utf-8'))
    for name,digest in frozen['files'].items():assert sha(ROOT/name)==digest
    assert not RUN.exists() and not OWN_PRIVATE.exists() and shutil.which('pwsh')
    old=load('repair12_owned_primitives',HERE.parent/'repair_11/supervisor_v4.py')
    prior=load('repair12_runtime_receipt',HERE.parent/'repair_11/run_probe_v2.py')
    assert old.powershell("@(Get-CimInstance Win32_Process -Filter \"Name='kit.exe'\" | Select-Object -ExpandProperty ProcessId) | ConvertTo-Json -Compress").strip() in ('','[]')
    before_runtime=prior.runtime();persistent={str(p):sha(p) for p in (PRIVATE/'ca/rootCA.pem',PRIVATE/'xr-demo.test.pem',PRIVATE/'xr-demo.test-key.pem')}
    RUN.mkdir();save('before.json',dict(runtime=before_runtime,persistent_hashes=persistent))
    sys.path.insert(0,str(ROOT))
    from tools import launch_xr_interface as launcher,launch_kit1103
    proc=None;outcome=None;node=None;node_started=False;node_finished=False;node_log=None;owned={};hashes={}
    inventory=old.Inventory()
    try:
        create_config();launcher.load_config(OWN_PRIVATE/'interface.json');launcher.verify();launch_kit1103.prepare_profile()
        command=launcher.build_command(KIT)+['--/log/file='+str(RUN/'kit.log'),'--exec',str(HERE/'control_native.py')]
        env=launcher.build_child_environment(OWN_PRIVATE/'interface.json');env.update(TASK32_CONTROL_OUT=str(RUN),XR_GATEWAY_WEBSOCKETS_PATH=WS)
        startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
        began=time.monotonic();deadline=began+240
        def tick(delay):
            nonlocal node,node_started,node_finished,node_log,node_deadline
            if not node_started and (RUN/'ready.json').exists():
                node_started=True
                ready=json.loads((RUN/'ready.json').read_text(encoding='utf-8'));assert ready==dict(ready=True,pid=proc.pid)
                child=dict(os.environ,NODE_EXTRA_CA_CERTS=str(PRIVATE/'ca/rootCA.pem'),TASK32_CONTROL_CONFIG=str(OWN_PRIVATE/'control.json'),TASK32_CONTROL_RESULT=str(RUN/'client-result.json'))
                for key in ('NODE_TLS_REJECT_UNAUTHORIZED','NODE_OPTIONS','NODE_DEBUG','NODE_DEBUG_NATIVE','DEBUG','SSL_CERT_FILE','SSL_CERT_DIR'):child.pop(key,None)
                node_log=(RUN/'node.log').open('xb')
                node=subprocess.Popen([NODE,str(HERE/'control_client.mjs')],cwd=ROOT,env=child,stdin=subprocess.DEVNULL,stdout=node_log,stderr=node_log,startupinfo=startup)
                node_deadline=time.monotonic()+15
                save('node-pid.json',dict(pid=node.pid,exe_sha256=sha(NODE),launch_utc_ns=time.time_ns()))
                observation=old.query('ProcessId',[node.pid],'root',inventory)
                save('node-identity.json',dict(rows=[asdict(row) for row in observation.rows],complete=observation.complete))
            if node is not None and not node_finished and (node.poll() is not None or time.monotonic()>=node_deadline):
                natural=node.poll() is not None
                if not natural:node.kill()
                code=node.wait(timeout=10);node_finished=True;node_log.close()
                save('node-done.json',dict(exit=code,natural_exit=natural,timed_out=not natural))
            time.sleep(delay)
        node_deadline=None
        with (RUN/'console.log').open('xb') as log:
            proc=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,startupinfo=startup)
            digest=sha(command[0]);save('launch-pid.json',dict(pid=proc.pid,argv=command,executable_sha256=digest,launch_utc_ns=time.time_ns()))
            rows=old.query('ProcessId',[proc.pid],'root',inventory).rows
            if len(rows)==1 and Path(rows[0].exe).resolve()==Path(command[0]).resolve():
                root=rows[0];owned[root.pid]=root;hashes[root.pid]=digest;save('launch-identity.json',dict(identity=asdict(root),executable_sha256=digest))
            else:inventory.gap('root','schema')
            outcome=old.monitor(proc,owned,hashes,deadline,save,inventory,stop_fn=stop_owned,sleep=tick)
    finally:
        if node is not None and not node_finished:
            natural=node.poll() is not None
            if not natural:node.kill()
            save('node-finally.json',dict(exit=node.wait(timeout=10),natural_exit=natural))
        if node_log is not None:node_log.close()
        if proc is not None and outcome is None:
            outcome=old.monitor(proc,owned,hashes,time.monotonic(),save,inventory,stop_fn=stop_owned)
        if OWN_PRIVATE.exists():
            assert OWN_PRIVATE.resolve().parent==PRIVATE.resolve() and not OWN_PRIVATE.is_symlink()
            # Only exact files created above; no recursion or persistent credential deletion.
            for name in ('control.json','interface.json'):
                path=OWN_PRIVATE/name
                if path.exists():path.unlink()
            OWN_PRIVATE.rmdir()
        preservation();after_runtime=prior.runtime()
        save('after.json',dict(runtime_unchanged=after_runtime==before_runtime,persistent_unchanged=all(sha(path)==digest for path,digest in persistent.items()),source51_unchanged=True,private_removed=not OWN_PRIVATE.exists()))
    native=None;client=None
    for name,limit in (('native-result.json',32768),('client-result.json',4096)):
        path=RUN/name
        if path.exists() and path.stat().st_size<=limit:
            value=json.loads(path.read_text(encoding='utf-8'))
            if name=='native-result.json':native=value
            else:client=value
    summary=dict(native_execution_passed=native is not None and native.get('passed') is True,
                 control_passed=client is not None and client.get('passed') is True,
                 shutdown_passed=native is not None and len(native.get('cleanup',[]))==3 and all(row.get('passed') is True for row in native['cleanup']),
                 inventory_complete=outcome is not None and outcome['inventory']['inventory_complete'],
                 process_exit=outcome['actual_exit_code'] if outcome else None,
                 owned_cleanup_complete=outcome is not None and outcome['remaining_owned']==[] and not outcome['cleanup_errors'],
                 runtime_acceptance=False)
    save('acquisition-summary.json',summary)
    return 0 if all(summary[key] for key in ('native_execution_passed','control_passed','shutdown_passed','inventory_complete','owned_cleanup_complete')) and summary['process_exit']==0 else 1

if __name__=='__main__':raise SystemExit(main())
