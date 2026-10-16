import ast,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
os.environ['TMP']=os.environ['TEMP']='C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-xr8-hotspot-repair1-preqa-anchor.json')
gate=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'),approved_anchor=anchor,expected_anchor_digest='30a106352e80af4a28b01681112e38af1612e22b5cd59e400e17e3b686a9036d')
(OUT/'pre_qa_independent.json').write_text(json.dumps(gate,indent=2)+'\n',encoding='utf8');assert gate['result']=='PRE_QA_READY'
baseline=anchor.parent/'task35-hotspot-repair1-preservation.json'
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='a05f0f85482372a3a3551c9cd8b3b16a3d6b9d7b35888b35fa503191001522b7'
b=json.loads(baseline.read_text(encoding='utf8'));protected=dict(b['protected_files'])
before_hash=protected.pop('tools/xr_demo_kit_bootstrap.py')
before=ROOT/'docs/qa/evidence/TASK-0035/orchestrator/hotspot_repair1/before/tools/xr_demo_kit_bootstrap.py'
assert hashlib.sha256(before.read_bytes()).hexdigest()==before_hash
allowed={'tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','tests/test_xr_demo_packaging.py','docs/XR_DEMO_EXE.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'}
protected.update({n:h for n,h in b['before_sources'].items() if n not in allowed})
changed=[n for n,h in protected.items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h]
main=subprocess.check_output(['git','rev-parse','main'],text=True).strip();head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
assert not changed and main==b['main'] and head==b['head']
source=json.loads((ROOT/'docs/qa/evidence/TASK-0035/implementation/hotspot_repair1/source-receipt.json').read_text(encoding='utf8'))
for row in source['files']:assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
build=json.loads((ROOT/'dist/xr-demo/build-receipt.json').read_text(encoding='utf8'))
for row in build['bundled_launcher_sources']+build['external_sources']:assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
expected='48b231a085a3db59a855f0f7ee4921e10465de9e890a534588be79bb682a1136'
for exe in (ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe',Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')):assert exe.stat().st_size==12957013 and hashlib.sha256(exe.read_bytes()).hexdigest()==expected
toc=ast.literal_eval((ROOT/'build/xr-demo/work/LLM-PDA-XR-Demo/Analysis-00.toc').read_text())
for f in ('launcher.profile.json','interface-template.json','control-template.json','.pem','.key','mkcert','archived-lease','llmpda_xr_gateway','llm_pda_simulator'):assert f not in str(toc),f
result=subprocess.run([str(ROOT/'build/xr-demo-build-env/Scripts/python.exe'),str(ROOT/'tools/build_xr_demo_exe.py'),'--inspect-artifact','D:/ov/XR Demo/LLM-PDA-XR-Demo.exe'],capture_output=True,text=True,check=True)
inventory=json.loads(result.stdout);assert not inventory['missing_required_modules'] and not inventory['forbidden_modules']
(OUT/'bundle_inventory.json').write_text(json.dumps(inventory,indent=2)+'\n',encoding='utf8')
from tools import xr_demo_hotspot as hotspot,xr_demo_lan as lan,xr_demo_runtime as runtime
facts=hotspot.snapshot(dll_scope=runtime.child_dll_scope,sanitize=runtime.sanitized_environment);native=lan.native_snapshot();selected=hotspot.select_hotspot(facts,native)
assert facts['standard_token'] and any(r['if_type']==6 and r['oper']==1 for r in native)
(OUT/'hotspot_snapshot.json').write_text(json.dumps({'facts':facts,'native':native,'selected':selected},indent=2)+'\n',encoding='utf8')
record={'gate':gate['result'],'protected_files':len(protected),'changed':changed,'main':main,'head':head,'approved_bootstrap_delta_before_preserved':True,'exe_sha256':expected,'selected':selected,'commands':[]}
(OUT/'admission.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');print(json.dumps({'gate':gate['result'],'protected':len(protected),'selected':selected}),flush=True)
for label,args in [('project',['tools/validate_project.py']),('usd',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('full',['-m','unittest','discover','-s','tests','-v']),('extension',['tools/build_extension.py'])]:
    start=time.time()
    with (OUT/(label+'.log')).open('w',encoding='utf8') as stream:r=subprocess.run([sys.executable]+args,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
    record['commands'].append({'check':label,'command':[sys.executable]+args,'exit_code':r.returncode,'seconds':time.time()-start,'log_sha256':hashlib.sha256((OUT/(label+'.log')).read_bytes()).hexdigest()})
    (OUT/'admission.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');print(label,r.returncode,flush=True);assert r.returncode==0,label
