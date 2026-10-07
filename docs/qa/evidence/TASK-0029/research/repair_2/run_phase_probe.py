"""Owned single native diagnosis using accepted launch composition, no TLS listener."""
import hashlib,json,os,pathlib,subprocess,sys,time,uuid
ROOT=pathlib.Path(__file__).resolve().parents[6]
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_meta_xr_simulator as base,launch_kit1103
KIT=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
OUT=HERE/('phase_'+uuid.uuid4().hex);OUT.mkdir()
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
def inventory():
    r=subprocess.run(['powershell','-NoProfile','-Command','Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CreationDate | ConvertTo-Json -Depth 3'],capture_output=True,text=True,check=True)
    return json.loads(r.stdout)
before=inventory();write('processes_before.json',before)
assert not any(x['Name'].lower()=='kit.exe' for x in before),'Preexisting Kit; leave untouched'
runtime=base.validate_inputs(KIT,base.DEFAULT_RUNTIME_MANIFEST,ROOT/'scenes/highway_v4_interface.json')
cmd=base.build_command(KIT,ROOT/'scenes/highway_v4_interface.json',migration_receipt=ROOT/'apps/kit1103/application_provenance.json')
cmd+=['--/log/file='+str(OUT/'kit.log'),'--exec',str(HERE/'native_phase_probe.py')]
env=base.build_child_environment(runtime)
env.pop('LLMPDA_XR_GATEWAY_CONFIG',None)
env['TASK29_PHASE_OUT']=str(OUT)
launch_kit1103.prepare_profile()
write('launch.json',{'command':cmd,'network_listener':False,'source_sha256':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()})
with (OUT/'console.log').open('wb') as log:
    proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    write('ownership.json',{'pid':proc.pid,'started':time.time(),'before_ids':[x['ProcessId'] for x in before]})
    print(str(OUT),proc.pid,flush=True)
    try:code=proc.wait(timeout=160)
    except subprocess.TimeoutExpired:
        write('timeout.json',{'pid':proc.pid,'owned_only':True});proc.terminate();code=proc.wait(timeout=15)
    write('exit.json',{'exit_code':code,'source_sha256_after':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()})
write('processes_after.json',inventory())
print('EXIT',code,flush=True)
