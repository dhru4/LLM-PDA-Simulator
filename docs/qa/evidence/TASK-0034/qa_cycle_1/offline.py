import ast,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
os.environ['TMP']=os.environ['TEMP']='C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task34-xr8-lan-preqa-anchor.json')
gate=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0034-xr-task-08-dynamic-lan.md'),approved_anchor=anchor,expected_anchor_digest='bd5ff79f7ba66072f4b176efcaf6bc39a7d916bd69a33769a232d7b66dc0eef4')
(OUT/'pre_qa_independent.json').write_text(json.dumps(gate,indent=2)+'\n',encoding='utf8');assert gate['result']=='PRE_QA_READY'
baseline=anchor.parent/'task34-preservation-baseline.json'
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='94dc1daaa626dd19776d12293390676cdddff6d4864eec26bfd54f651c21744e'
b=json.loads(baseline.read_text(encoding='utf8'))
changed=[n for n,h in b['protected_files'].items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h]
for n in ('tools/xr_demo_launcher.py','tools/xr_demo_kit_bootstrap.py'):
    assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==b['previous_candidate'][n]
assert not changed
main=subprocess.check_output(['git','rev-parse','main'],text=True).strip();assert main==b['main']
for row in json.loads((ROOT/'docs/qa/evidence/TASK-0034/implementation/source-receipt.json').read_text(encoding='utf8'))['files']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
build=json.loads((ROOT/'dist/xr-demo/build-receipt.json').read_text(encoding='utf8'))
for row in build['bundled_launcher_sources']+build['external_sources']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
expected='b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63'
for exe in (ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe',Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')):
    assert exe.stat().st_size==12938332 and hashlib.sha256(exe.read_bytes()).hexdigest()==expected
t=ast.literal_eval((ROOT/'build/xr-demo/work/LLM-PDA-XR-Demo/Analysis-00.toc').read_text())
for forbidden in ('interface-template.json','control-template.json','launcher.profile.json','.pem','.key','mkcert','llmpda_xr_gateway','llm_pda_simulator'):
    assert forbidden not in str(t),forbidden
result=subprocess.run([str(ROOT/'build/xr-demo-build-env/Scripts/python.exe'),str(ROOT/'tools/build_xr_demo_exe.py'),'--inspect-artifact','D:/ov/XR Demo/LLM-PDA-XR-Demo.exe'],capture_output=True,text=True,check=True)
inventory=json.loads(result.stdout);assert not inventory['missing_required_modules'] and not inventory['forbidden_modules']
(OUT/'bundle_inventory.json').write_text(json.dumps(inventory,indent=2)+'\n',encoding='utf8')
from tools import xr_demo_lan as lan
snapshot=lan.native_snapshot();selected=lan.select_lan(snapshot)
(OUT/'adapter_snapshot.json').write_text(json.dumps({'snapshot':snapshot,'selected':selected},indent=2)+'\n',encoding='utf8')
record={'gate':gate['result'],'protected_files':len(b['protected_files']),'changed':changed,'main':main,'exe_sha256':expected,'current_selected':selected,'commands':[]}
(OUT/'admission.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps({'gate':gate['result'],'protected':len(b['protected_files']),'selected':selected}),flush=True)
for label,args in [('project',['tools/validate_project.py']),('usd',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('full',['-m','unittest','discover','-s','tests','-v']),('extension',['tools/build_extension.py'])]:
    began=time.time()
    with (OUT/(label+'.log')).open('w',encoding='utf8') as stream:
        p=subprocess.run([sys.executable]+args,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
    record['commands'].append({'check':label,'command':[sys.executable]+args,'exit_code':p.returncode,'seconds':time.time()-began,'log_sha256':hashlib.sha256((OUT/(label+'.log')).read_bytes()).hexdigest()})
    (OUT/'admission.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    print(label,p.returncode,flush=True);assert p.returncode==0,label
