"""Preparation only until exact Root admission; one desktop residual process."""
import argparse,hashlib,json,os,pathlib,subprocess,sys,tempfile,time,uuid
import support as s
ROOT=s.ROOT;HERE=pathlib.Path(__file__).resolve().parent;KIT=s.KIT
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
from tools import launch_kit1103
PIP=pathlib.Path('C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle')
NODE=pathlib.Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
DESKTOP_PROFILE=s.PROFILE.parents[2]/'llmpda.sim/0.1/user.config.json'
def profiles():
 old=s.PROFILE
 try:
  s.PROFILE=DESKTOP_PROFILE
  desktop=s.safe_profile_snapshot() if DESKTOP_PROFILE.exists() else {'present':False}
 finally:s.PROFILE=old
 return {'xr':s.safe_profile_snapshot(),'desktop':desktop}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--out',required=True,type=pathlib.Path);parser.add_argument('--mode',required=True,choices=('pre','post'));parser.add_argument('--admission',required=True,type=pathlib.Path);args=parser.parse_args();out=args.out.resolve()
 if out.exists() or not out.is_relative_to(ROOT/'docs/qa/evidence/TASK-0032'):raise ValueError('unique evidence path')
 freeze=s.read(HERE/'freeze.json');recipe=s.read(HERE/'recipe.json');admission=s.read(args.admission)
 assert admission['runtime_authorized'] and admission['mode']==args.mode and admission['helper_freeze_sha256']==s.sha(HERE/'freeze.json') and admission['profile_facts']==profiles()
 assert all(s.sha(HERE/p)==h for p,h in freeze['files'].items())
 for p,h in recipe['static_pins'].items():assert s.sha(pathlib.Path(p) if pathlib.Path(p).is_absolute() else ROOT/p)==h,p
 before=s.inventory();assert not any(p['Name'].lower()=='kit.exe' for p in before) and not s.listeners()
 source=s.source_facts();command=launch_kit1103.build_command(KIT,mode='desktop')
 # Validate accepted application inventory before minting finite credentials.
 os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=str(PIP);sys.path.insert(0,str(PIP));import websockets
 assert websockets.__version__=='12.0' and pathlib.Path(websockets.__file__).resolve().is_relative_to(PIP)
 out.mkdir();private=pathlib.Path(tempfile.gettempdir())/('task32-native-residual-'+uuid.uuid4().hex);process=None;identity=None;code=1;natural=True
 def save(n,v):(out/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
 save('source_before.json',source);save('processes_before.json',before);save('profiles_before.json',profiles());save('admission_copy.json',admission)
 try:
  with (out/'credential_setup.log').open('xb') as log:subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Port','19443'],stdout=log,stderr=subprocess.STDOUT,check=True)
  path=private/'gateway.json';config=s.read(path);condition=s.read(ROOT/'conditions/no_warning_control.json');scenario=s.read(ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json')
  context={'participant_id':'QA32_RESIDUAL_'+uuid.uuid4().hex[:12],'session_id':'native_residual','trial_number':1,'condition_id':condition['condition_id']}
  control={'id':'control','label':'No warning diagnostic','scenario':scenario,'condition':condition,'runtime_mode':'VALIDATION','warning_execution_mode':'PREPARED','context':context,'warning_acknowledged':True}
  config.update(protocol_version=4,permissions=['status','catalog','select','PREPARE','START','RESET','ABORT'],catalog=[control]);path.write_text(json.dumps(config))
  save('private_inputs.json',{'control_sha256':s.sha(path),'ca_sha256':s.sha(private/'ca.pem'),'grant_expires_at':config['grant_expires_at'],'synthetic_context':True,'secret_contents_recorded':False})
  command+=['--ext-folder',str(ROOT/'app_exts'),'--enable','llmpda.xr.gateway','--/log/file='+str(out/'kit.log'),'--exec',str(HERE/'native.py')]
  parent={k:v for k,v in os.environ.items() if not k.startswith(('LLMPDA_XR_','TASK31_','TASK32_','XR_GATEWAY_'))};env=launch_kit1103.build_child_environment(parent)
  env.update(LLMPDA_XR_GATEWAY_CONFIG=str(path),LLMPDA_XR_CONTROL_VERSION='4',TASK32_RESIDUAL_ROOT=str(ROOT),TASK32_RESIDUAL_OUT=str(out),TASK32_NODE=str(NODE),TASK32_AUDIT_MODE=args.mode,NODE_EXTRA_CA_CERTS=str(private/'ca.pem'),XR_GATEWAY_WEBSOCKETS_PATH=str(PIP),PYTHONDONTWRITEBYTECODE='1')
  save('launch.json',{'argv':command,'mode':'desktop','node_verified_TLS':True,'browser':False,'max_trial_count':0,'deadline_seconds':360,'helper_freeze_sha256':s.sha(HERE/'freeze.json')})
  launch_kit1103.prepare_profile()
  with (out/'console.log').open('xb') as log:
   process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT);identity=next(p for p in s.inventory() if p['ProcessId']==process.pid);save('ownership.json',{'identity':identity,'direct_child':True});print(json.dumps({'kit_pid':process.pid,'out':str(out)}),flush=True)
   try:code=process.wait(timeout=360)
   except subprocess.TimeoutExpired:
    natural=False;current=next((p for p in s.inventory() if p['ProcessId']==process.pid),None);assert current and all(current[k]==identity[k] for k in ('ProcessId','CreationUtc','ExecutablePath','ParentProcessId'));save('forced_exit_failure.json',{'identity':current});process.terminate();code=process.wait(15)
 finally:
  save('exit.json',{'code':code,'natural':natural});save('source_after.json',s.source_facts());save('processes_after.json',s.inventory());save('listeners_after.json',s.listeners());save('profiles_after.json',profiles())
  if private.exists():subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'tools/create_xr_gateway_credentials.ps1'),'-PrivateDirectory',str(private),'-Cleanup'],check=True)
  save('credentials_cleanup.json',{'removed':not private.exists(),'persistent_browser_TLS_untouched':True})
 return code if natural else 1
if __name__=='__main__':raise SystemExit(main())

