import hashlib,json,os,pathlib,secrets,subprocess,sys,tempfile,time,uuid
ROOT=pathlib.Path(__file__).resolve().parents[5];HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import launch_xr_interface as launcher,launch_kit1103
from offline import snapshot,preservation
KIT=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
OUT=HERE/('feature_'+uuid.uuid4().hex);OUT.mkdir()
private=pathlib.Path(tempfile.gettempdir())/('task32-qa-'+uuid.uuid4().hex)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
def inventory():
    r=subprocess.run(['powershell','-NoProfile','-Command','Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CreationDate | ConvertTo-Json -Depth 3'],capture_output=True,text=True,check=True)
    return json.loads(r.stdout)
before=inventory();write('processes_before.json',before)
assert not any(x['Name'].lower()=='kit.exe' for x in before),'Preexisting Kit; do not interfere'
write('source_before.json',snapshot());assert not snapshot()['mismatches']
write('helper_inputs_before.json',{str(p):sha(p) for p in HERE.iterdir() if p.suffix in ('.py','.mjs')})
code=1
try:
    with (OUT/'credential_setup.log').open('w') as log:subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Port','19443'],stdout=log,stderr=subprocess.STDOUT,check=True)
    path=private/'gateway.json';config=json.loads(path.read_text());config['protocol_version']=4
    config['permissions']=['status','catalog','select','PREPARE','START','RESET','ABORT']
    fixture=ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
    inputs={str(fixture):'4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2',str(ROOT/'conditions/fixed_visual_only.json'):'6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94',str(ROOT/'conditions/no_warning_control.json'):'69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089'}
    assert all(sha(p)==h for p,h in inputs.items());write('approved_input_hashes.json',inputs)
    condition=json.loads((ROOT/'conditions/no_warning_control.json').read_text())
    config['catalog']=[{'id':'control','label':'No warning diagnostic','scenario':json.loads(fixture.read_text()),'condition':condition,'runtime_mode':'VALIDATION','warning_execution_mode':'PREPARED','context':{'participant_id':'QA32_PRIVATE_'+uuid.uuid4().hex[:12],'session_id':'smoke','trial_number':1,'condition_id':condition['condition_id']},'warning_acknowledged':True}]
    visual=json.loads((ROOT/'conditions/fixed_visual_only.json').read_text())
    base=config['catalog'][0]
    config['catalog'].append(dict(base,id='visual',label='Fixed visual diagnostic',condition=visual,context=dict(base['context'],trial_number=2,condition_id=visual['condition_id'])))
    path.write_text(json.dumps(config))
    interface=private/'interface.json';interface.write_text(json.dumps({'address':'127.0.0.1','port':19444,'authority':'localhost:19444','origin':'https://localhost','certificate':config['certificate'],'private_key':config['private_key'],'control_config':str(path),'enrollment_proof':secrets.token_urlsafe(32),'development_enabled':False,'media':{'perEyeWidth':1024,'perEyeHeight':1024,'deviceFrameRate':72,'maxStreamingBitrateKbps':20000},'lan_approved':False}))
    # The native composition reads the same strict interface config even though no HTTPS server/browser is launched.
    data=json.loads(interface.read_text());data['authority']='localhost';data['port']=443;interface.write_text(json.dumps(data))
    launcher.load_config(interface);write('private_input_fingerprints.json',{'control_sha256':sha(path),'interface_sha256':sha(interface),'public_ca_sha256':sha(private/'ca.pem'),'contents_redacted':True})
    command=launcher.build_command(KIT)+['--/log/file='+str(OUT/'kit.log'),'--exec',str(HERE/'native_feature.py')]
    env=launcher.build_child_environment(interface);env.update(TASK32_QA_OUT=str(OUT),TASK32_CONTROL_CONFIG=str(path),NODE_EXTRA_CA_CERTS=str(private/'ca.pem'),XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle')
    launch_kit1103.prepare_profile()
    subprocess.run([sys.executable,str(HERE/'capture_runtime_dependencies.py'),str(OUT/'runtime_dependencies_before.json')],check=True)
    write('launch.json',{'command':command,'tls':'Node verified ephemeral public CA, no browser trust claim','source_scene_sha256':sha(ROOT/'scenes/highway_v4_physics.usda'),'kit_sha256':sha(command[0])})
    with (OUT/'console.log').open('wb') as log:
        process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        owned=next(x for x in inventory() if x['ProcessId']==process.pid)
        write('ownership.json',{'pid':process.pid,'identity':owned,'started':time.time()});print(str(OUT),process.pid,flush=True)
        try:code=process.wait(timeout=240)
        except subprocess.TimeoutExpired:
            current=next((x for x in inventory() if x['ProcessId']==process.pid),None)
            assert current and all(current[k]==owned[k] for k in ('ProcessId','CreationDate','ExecutablePath'))
            write('timeout.json',{'identity_verified':True,'forced_exit_is_failure':True});process.terminate();code=process.wait(timeout=15)
        write('exit.json',{'exit_code':code,'natural':not (OUT/'timeout.json').exists(),'source_scene_sha256_after':sha(ROOT/'scenes/highway_v4_physics.usda')})
    write('processes_after.json',inventory());write('source_after.json',snapshot());write('preservation_after.json',preservation())
    subprocess.run([sys.executable,str(HERE/'capture_runtime_dependencies.py'),str(OUT/'runtime_dependencies_after.json')],check=True)
finally:
    if private.exists():subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Cleanup'],check=True)
    write('credentials_cleanup.json',{'removed':not private.exists()})
raise SystemExit(code)
