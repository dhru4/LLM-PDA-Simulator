import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7]
OUT=Path(__file__).resolve().parent/'final02'
OUT.mkdir(exist_ok=False)
def fingerprint():
    before=json.loads((OUT.parent/'checkpoint-before.json').read_text())
    return {'files':{p:{'bytes':(ROOT/p).stat().st_size,'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest()} for p in before['files']}}
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2)
save('checkpoint-validation.json',fingerprint())
node='C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
commands=[('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_warning_view.py','-v']),
 ('composition',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v']),
 ('javascript',[node,'--test','--test-reporter=tap',*[str(p) for folder in ('xr_gateway','xr_participant') for p in sorted((ROOT/'clients'/folder/'tests').glob('*.test.mjs'))]]),
 ('project',[sys.executable,'tools/validate_project.py']),
 ('usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
 ('unittest',[sys.executable,'-m','unittest','discover','-s','tests','-v']),
 ('build',[sys.executable,'tools/build_extension.py'])]
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle')
results=[]
for name,command in commands:
    start=time.monotonic();log=OUT/(name+'-final.log')
    with log.open('xb') as output:result=subprocess.run(command,cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT)
    results.append(dict(name=name,command=command,exit=result.returncode,seconds=round(time.monotonic()-start,3),log=log.name,sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
    print(name,result.returncode,flush=True)
save('results.json',results);save('checkpoint-after.json',fingerprint())
