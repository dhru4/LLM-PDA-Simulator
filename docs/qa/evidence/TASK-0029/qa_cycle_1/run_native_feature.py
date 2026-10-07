import hashlib,json,os,pathlib,subprocess,sys,tempfile,time,uuid
ROOT=pathlib.Path(__file__).resolve().parents[5];HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_xr_gateway as launcher,launch_meta_xr_simulator as base,launch_kit1103
KIT=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
OUT=HERE/('feature_'+uuid.uuid4().hex);OUT.mkdir()
private=pathlib.Path(tempfile.gettempdir())/('task29-qa-'+uuid.uuid4().hex)
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
def inventory():
    r=subprocess.run(['powershell','-NoProfile','-Command','Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CreationDate | ConvertTo-Json -Depth 3'],capture_output=True,text=True,check=True)
    return json.loads(r.stdout)
before=inventory();write('processes_before.json',before)
assert not any(x['Name'].lower()=='kit.exe' for x in before),'Preexisting Kit; do not interfere'
try:
    with (OUT/'credential_setup.log').open('w') as log:subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Port','19443'],stdout=log,stderr=subprocess.STDOUT,check=True)
    path=private/'gateway.json';config=json.loads(path.read_text())
    config['permissions']=['status','catalog','select','START','RESET','ABORT']
    config['catalog']=[{'id':'demo','label':'No warning control','scenario':json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text()),'condition':json.loads((ROOT/'conditions/no_warning_control.json').read_text()),'runtime_mode':'VALIDATION','warning_execution_mode':'PREPARED','context':{'participant_id':'QA29_'+uuid.uuid4().hex[:12],'session_id':'smoke','trial_number':1},'warning_acknowledged':True}]
    visual=dict(config['catalog'][0]);visual.update(id='visual',label='Fixed visual only',condition=json.loads((ROOT/'conditions/fixed_visual_only.json').read_text()))
    config['catalog'].append(visual)
    path.write_text(json.dumps(config));config.clear()
    runtime=base.validate_inputs(KIT,base.DEFAULT_RUNTIME_MANIFEST,ROOT/'scenes/highway_v4_interface.json')
    cmd=launcher.build_command(KIT,ROOT/'scenes/highway_v4_interface.json',migration_receipt=ROOT/'apps/kit1103/application_provenance.json')
    cmd+=['--/log/file='+str(OUT/'kit.log'),'--exec',str(HERE/'native_feature.py')]
    env=base.build_child_environment(runtime);env.update(LLMPDA_XR_GATEWAY_CONFIG=str(path),TASK29_QA_OUT=str(OUT),NODE_EXTRA_CA_CERTS=str(private/'ca.pem'))
    launch_kit1103.prepare_profile()
    write('launch.json',{'command':cmd,'private_config_external':True,'tls_trust':'NODE_EXTRA_CA_CERTS ephemeral public CA','source_sha256':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()})
    with (OUT/'console.log').open('wb') as log:
        proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        write('ownership.json',{'pid':proc.pid,'started':time.time(),'before_ids':[x['ProcessId'] for x in before]})
        print(str(OUT),proc.pid,flush=True)
        try:code=proc.wait(timeout=240)
        except subprocess.TimeoutExpired:
            write('timeout.json',{'pid':proc.pid,'owned_process_only':True});proc.terminate();code=proc.wait(timeout=15)
        write('exit.json',{'exit_code':code,'source_sha256_after':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()})
    write('processes_after.json',inventory())
finally:
    if private.exists():
        subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Cleanup'],check=True)
    write('credentials_cleanup.json',{'removed':not private.exists()})

