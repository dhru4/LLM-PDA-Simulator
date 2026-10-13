import sys,os,json,time,subprocess,urllib.request
from pathlib import Path
sys.dont_write_bytecode=True
from prepare import ROOT,OUT,old,sha,save,current_dependencies
from preflight import FailureDeadline
from tools import launch_xr_interface as launcher,launch_kit1103
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=old.WS
from tools.serve_xr_participant import websocket_api
websocket_api()
import websockets
assert websockets.__version__=='12.0'
save('parent_dependency_preflight.json',{'version':websockets.__version__,'path':websockets.__file__,'sha256':sha(websockets.__file__),'configured_parent':True})
PRIVATE=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7');KIT=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
def inventory():return json.loads(subprocess.check_output(['powershell','-NoProfile','-Command','Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CreationDate | ConvertTo-Json -Depth 3'],text=True))
assert not (OUT/'launch.json').exists()
before=inventory();save('processes_before.json',before);assert not any(x['Name'].lower()=='kit.exe' for x in before)
dependencies=current_dependencies();save('dependency_before_launch.json',dependencies)
expected_profile=json.loads((OUT/'current_profile.json').read_text())
assert dependencies['profile']['raw_sha256']==expected_profile['raw_sha256']
save('source_before_launch.json',old.snapshot());assert not old.snapshot()['mismatches']
save('helper_freeze.json',{p.name:sha(p) for p in OUT.glob('*.py')})
config,control=launcher.load_config(PRIVATE/'interface.json');save('private_config_fingerprints.json',{n:sha(PRIVATE/n) for n in ('interface.json','control.json','xr-demo.test.pem')})
launcher.verify();launch_kit1103.prepare_profile();server=launcher.ParticipantServer(config,control);process=None;code=1
try:
    server.start()
    save('media_outcomes_started.json',{'utc':time.time(),'outcomes':server.get_media_outcomes()})
    response=urllib.request.urlopen('https://localhost:19444/participant/enroll',timeout=5);body=response.read();assert response.status==200
    save('default_tls_ready.json',{'status':response.status,'bytes':len(body),'default_certificate_and_hostname_verification':True,'origin':'https://localhost:19444'})
    safe_headers={name:response.headers.get(name) for name in ('Content-Security-Policy','Permissions-Policy','X-Content-Type-Options','Cache-Control','Referrer-Policy')}
    save('served_security_headers.json',{'route':'/participant/enroll','method':'GET','status':response.status,'headers':safe_headers,'auth_values_captured':False})
    command=launcher.build_command(KIT)+['--ext-folder',json.loads((OUT/'package_manifest.json').read_text())['folder'],'--/log/file='+str(OUT/'kit.log'),'--exec',str(OUT/'bootstrap.py')]
    env=launcher.build_child_environment(PRIVATE/'interface.json');env.update(TASK32_QA_OUT=str(OUT),XR_GATEWAY_WEBSOCKETS_PATH=old.WS)
    save('launch.json',{'command':command,'scene_sha256':sha(ROOT/'scenes/highway_v4_physics.usda'),'parent_pid':os.getpid(),'https_owned':True,'deadline_seconds':840})
    with (OUT/'console.log').open('wb') as log:
        process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        identity=next(x for x in inventory() if x['ProcessId']==process.pid);save('ownership.json',{'pid':process.pid,'identity':identity,'parent_pid':os.getpid()});print(json.dumps({'kit_pid':process.pid,'https_parent_pid':os.getpid(),'origin':'https://localhost:19444','proof_path':str(PRIVATE/'enrollment-proof.txt')}),flush=True)
        try:
            deadline=time.monotonic()+840;observations=[];last_outcome=None;ready_captured=False;admission=FailureDeadline()
            while process.poll() is None:
                receipt=OUT/'native_package_admission.json'
                if receipt.exists():
                    if receipt.stat().st_size>128*1024:raise ValueError('admission_receipt_bound')
                    if admission.observe(json.loads(receipt.read_text()),time.monotonic()):
                        current=next((x for x in inventory() if x['ProcessId']==process.pid),None)
                        code=admission.terminate(process,identity,current,save);break
                outcome=server.get_media_outcomes()
                if outcome!=last_outcome and len(observations)<32:
                    observations.append({'utc':time.time(),'outcomes':outcome});save('media_outcomes_observations.json',observations);last_outcome=outcome
                if (OUT/'native_ready.json').exists() and not ready_captured:
                    save('media_outcomes_native_ready.json',{'utc':time.time(),'outcomes':outcome});ready_captured=True
                if time.monotonic()>=deadline:raise subprocess.TimeoutExpired(command,840)
                try:process.wait(timeout=.25)
                except subprocess.TimeoutExpired:pass
            code=process.returncode if admission.first is None else 1
        except subprocess.TimeoutExpired:
            current=next((x for x in inventory() if x['ProcessId']==process.pid),None);assert current and all(current[k]==identity[k] for k in ('ProcessId','CreationDate','ExecutablePath'))
            save('forced_exit_failure.json',{'identity_verified':True});process.terminate();code=process.wait(15)
        save('exit.json',{'code':code,'natural':not (OUT/'forced_exit_failure.json').exists() and not (OUT/'failure_cleanup.json').exists(),'admission_failed':admission.first is not None,'cleanup_pass':False if admission.first is not None else None,'scene_sha256':sha(ROOT/'scenes/highway_v4_physics.usda')})
finally:
    save('media_outcomes_before_shutdown.json',{'utc':time.time(),'outcomes':server.get_media_outcomes()})
    server.shutdown();save('https_shutdown.json',{'returned':True})
    save('media_outcomes_after_shutdown.json',{'utc':time.time(),'outcomes':server.get_media_outcomes()})
    save('dependency_after.json',current_dependencies());save('source_after.json',old.snapshot());save('preservation_after.json',old.preservation());save('processes_after.json',inventory())
raise SystemExit(code)
