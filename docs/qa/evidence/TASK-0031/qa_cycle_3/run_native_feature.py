import hashlib,json,os,pathlib,subprocess,sys,tempfile,time,uuid
ROOT=pathlib.Path(__file__).resolve().parents[5];HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_xr_gateway as launcher,launch_meta_xr_simulator as base,launch_kit1103
KIT=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
MODE=sys.argv[1] if len(sys.argv)>1 else 'feature';OUT=HERE/(MODE+'_'+uuid.uuid4().hex);OUT.mkdir()
private=pathlib.Path(tempfile.gettempdir())/('task31-qa-'+uuid.uuid4().hex)
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
def inventory():
    r=subprocess.run(['powershell','-NoProfile','-Command','Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CreationDate | ConvertTo-Json -Depth 3'],capture_output=True,text=True,check=True)
    return json.loads(r.stdout)
before=inventory();write('processes_before.json',before)
assert not any(x['Name'].lower()=='kit.exe' for x in before),'Preexisting Kit; do not interfere'
write('helper_inputs_before.json',{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.iterdir() if p.suffix in ('.py','.mjs')})
try:
    with (OUT/'credential_setup.log').open('w') as log:subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Port','19443'],stdout=log,stderr=subprocess.STDOUT,check=True)
    path=private/'gateway.json';config=json.loads(path.read_text())
    config['protocol_version']=3
    config['permissions']=['status','catalog','select','START','RESET','ABORT']
    config['catalog']=[{'id':'demo','label':'No warning control','scenario':json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text()),'condition':json.loads((ROOT/'conditions/no_warning_control.json').read_text()),'runtime_mode':'VALIDATION','warning_execution_mode':'PREPARED','context':{'participant_id':'QA31_PRIVATE_'+uuid.uuid4().hex[:12],'session_id':'smoke','trial_number':1},'warning_acknowledged':True}]
    fixture=ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
    inputs={str(fixture):'4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2',str(ROOT/'conditions/fixed_visual_only.json'):'6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94',str(ROOT/'conditions/no_warning_control.json'):'69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089'}
    assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in inputs.items())
    write('approved_input_hashes.json',inputs)
    visual=dict(config['catalog'][0]);visual.update(id='visual',label='Fixed visual only diagnostic',scenario=json.loads(fixture.read_text()),condition=json.loads((ROOT/'conditions/fixed_visual_only.json').read_text()))
    config['catalog'].append(visual)
    control=dict(visual);control.update(id='control',label='No warning diagnostic',condition=json.loads((ROOT/'conditions/no_warning_control.json').read_text()))
    config['catalog'].append(control)
    for b in config['catalog']:b['context']=dict(b['context'],condition_id=b['condition']['condition_id'])
    if MODE=='feature':
        visual['description']=visual['condition']['description']
        bad=json.loads(json.dumps(config['catalog'][0]));bad['id']='bad';bad['scenario']['ego']['target_lane']='PRIVATE_ERROR_CANARY';config['catalog'].append(bad)
    path.write_text(json.dumps(config));config.clear()
    runtime=base.validate_inputs(KIT,base.DEFAULT_RUNTIME_MANIFEST,ROOT/'scenes/highway_v4_interface.json')
    cmd=launcher.build_command(KIT,ROOT/'scenes/highway_v4_interface.json',migration_receipt=ROOT/'apps/kit1103/application_provenance.json')
    cmd+=['--/log/file='+str(OUT/'kit.log'),'--exec',str(HERE/('native_'+MODE+'.py'))]
    env=base.build_child_environment(runtime);env.update(LLMPDA_XR_CONTROL_VERSION='3',LLMPDA_XR_GATEWAY_CONFIG=str(path),TASK31_QA_OUT=str(OUT),NODE_EXTRA_CA_CERTS=str(private/'ca.pem'))
    launch_kit1103.prepare_profile()
    subprocess.run([sys.executable,str(HERE/'capture_runtime_dependencies.py'),str(OUT/'runtime_dependencies_before.json')],check=True)
    write('launch.json',{'command':cmd,'private_config_external':True,'tls_trust':'NODE_EXTRA_CA_CERTS ephemeral public CA','source_sha256':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()})
    with (OUT/'console.log').open('wb') as log:
        proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        owned=next(x for x in inventory() if x['ProcessId']==proc.pid)
        write('ownership.json',{'pid':proc.pid,'identity':owned,'started':time.time(),'before_ids':[x['ProcessId'] for x in before]})
        print(str(OUT),proc.pid,flush=True)
        try:code=proc.wait(timeout=240)
        except subprocess.TimeoutExpired:
            current=next((x for x in inventory() if x['ProcessId']==proc.pid),None)
            assert current is not None and all(current[k]==owned[k] for k in ('ProcessId','CreationDate','ExecutablePath'))
            write('timeout.json',{'pid':proc.pid,'identity_verified':True,'forced_exit_is_failure':True});proc.terminate();code=proc.wait(timeout=15)
        write('exit.json',{'exit_code':code,'source_sha256_after':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()})
    write('processes_after.json',inventory())
    subprocess.run([sys.executable,str(HERE/'capture_runtime_dependencies.py'),str(OUT/'runtime_dependencies_after.json')],check=True)
finally:
    if private.exists():
        subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Cleanup'],check=True)
    write('credentials_cleanup.json',{'removed':not private.exists()})


