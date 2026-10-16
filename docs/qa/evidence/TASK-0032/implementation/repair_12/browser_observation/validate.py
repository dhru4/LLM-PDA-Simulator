"""Scoped offline validation and exact source preservation; no native execution."""
import difflib,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[6]
ALLOWED={'clients/xr_gateway/wss_transport.js','clients/xr_participant/app.js','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/security.test.mjs'}
baseline=json.loads((OUT/'checkpoint-before.json').read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checkpoint():return dict(baseline=baseline['baseline'],files={name:dict(bytes=(ROOT/name).stat().st_size,sha256=sha(ROOT/name)) for name in baseline['files']})
def preserved():
    qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_11'
    assert sha(qa/'sealed_hashes.json')=='ab42aa64796b6662226fc5e8388085c3ab48af7230aadf1d7a943d3e51c70cff'
    for name,digest in json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8')).items():assert sha(qa/name)==digest,name
    seals={'execution-sealed-hashes.json':'1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757','probe-v3-execution-seal.json':'4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d','probe-v4-execution-seal.json':'717a74aa5e605440d800be33cd8d7304fba96a806c2c28bc70ac663868c1a011'}
    for name,expected in seals.items():
        assert sha(OUT.parent.parent/'repair_11'/name)==expected
        for path,digest in json.loads((OUT.parent.parent/'repair_11'/name).read_text(encoding='utf-8')).items():assert sha(ROOT/path)==digest,path
    seal=OUT.parent/'control-execution-seal.json'
    assert sha(seal)=='7ab3226c058d36497895a80422af7f0f25ee3f3ea8534fb8312c086f0c3cd9f1'
    for name,digest in json.loads(seal.read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest,name
    return dict(control_observation91_unchanged=True,qa11_96_unchanged=True,v2_41_v3_50_v4_51_sealed_artifacts_unchanged=True)
def recover_previous(name):
    path=OUT/(Path(name).name+'.before')
    assert sha(path)==baseline['files'][name]['sha256']
    return path.read_text(encoding='utf-8')
before=checkpoint();assert {name for name in baseline['files'] if before['files'][name]!=baseline['files'][name]}==ALLOWED
preserved();raw=(json.dumps(before,sort_keys=True,indent=2)+'\n').encode();(OUT/'checkpoint-validation-start.json').write_bytes(raw)
diff=[]
for name in sorted(ALLOWED):
    old=recover_previous(name);new=(ROOT/name).read_text(encoding='utf-8')
    diff.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=name+' (before)',tofile=name+' (after)'))
(OUT/'scoped.diff').write_text(''.join(diff),encoding='utf-8',newline='\n')
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',PYTHONIOENCODING='utf-8')
commands=[('focused',['node','--test','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/security.test.mjs']),
 ('javascript',['node','--test','--test-reporter=tap',*map(str,sorted((ROOT/'clients/xr_gateway/tests').glob('*.mjs'))),*map(str,sorted((ROOT/'clients/xr_participant/tests').glob('*.mjs')))]),
 ('project',[sys.executable,'tools/validate_project.py']),('usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
 ('unittest',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,command in commands:
    start=time.monotonic();log=OUT/(name+'-final.log')
    with log.open('xb') as stream:process=subprocess.run(command,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    record=dict(name=name,command=command,exit=process.returncode,seconds=round(time.monotonic()-start,3),log=log.name,sha256=sha(log))
    results.append(record);(OUT/'results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8');print(json.dumps(record),flush=True)
after=checkpoint();assert before==after
(OUT/'checkpoint-after.json').write_bytes(raw)
comparison=dict(source_files=51,changed_paths=sorted(ALLOWED),unaffected47_unchanged=True,validation_bytes_unchanged=True,
    checkpoint_sha256=sha(OUT/'checkpoint-after.json'),preservation=preserved(),all_exits_zero=all(row['exit']==0 for row in results))
(OUT/'comparison.json').write_text(json.dumps(comparison,indent=2)+'\n',encoding='utf-8');print(json.dumps(comparison),flush=True)
raise SystemExit(0 if comparison['all_exits_zero'] else 1)
