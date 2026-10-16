"""Scoped offline validation, exact checkpoints, and sealed-history verification."""
import difflib,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent
TASK=ROOT/'docs/qa/evidence/TASK-0032'
ALLOWED={'clients/xr_participant/app.js','clients/xr_participant/tests/app.test.mjs'}
baseline=json.loads((OUT/'checkpoint-before.json').read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2,sort_keys=True);stream.write('\n')
def checkpoint():return dict(baseline=baseline['baseline'],files={name:dict(bytes=(ROOT/name).stat().st_size,sha256=sha(ROOT/name)) for name in baseline['files']})
def verify(path,base,expected=None,wrapped=False):
    if expected:assert sha(path)==expected,path
    data=json.loads(path.read_text(encoding='utf-8'));values=data['files'] if wrapped else data
    for name,digest in values.items():assert sha(base/name)==digest,name
    return dict(path=str(path.relative_to(ROOT)),sha256=sha(path),files=len(values),unchanged=True)
def preserved():
    return [
      verify(TASK/'qa_cycle_13_resume_20261009/sealed_hashes.json',TASK/'qa_cycle_13_resume_20261009','50bc1c22f0407791623a3fd0a6e97018ceb2b9a362f0bea1d16aadac9f717f31'),
      verify(TASK/'qa_cycle_13/operator_wait_sealed_hashes.json',TASK/'qa_cycle_13'),
      verify(TASK/'qa_cycle_12/sealed_hashes.json',TASK/'qa_cycle_12','26ec30a3ec9ad8417977ee26d2b8cd87319bce71b935844bf73b8442b67cee1e'),
      verify(TASK/'implementation/repair_13/browser_helper_v3/freeze.json',ROOT,'85cd1996741e47c0031e552e511b95ff2d38be042f29200a724c4a5e933789b1',True),
      verify(TASK/'implementation/repair_12/control-execution-seal.json',ROOT,'7ab3226c058d36497895a80422af7f0f25ee3f3ea8534fb8312c086f0c3cd9f1'),
    ]
before=checkpoint();assert {name for name in baseline['files'] if before['files'][name]!=baseline['files'][name]}==ALLOWED
preservation=preserved();save('preservation-before.json',preservation);save('checkpoint-validation-start.json',before)
diff=[]
for name in sorted(ALLOWED):
    old=OUT/(Path(name).name+'.before');assert sha(old)==baseline['files'][name]['sha256']
    diff.extend(difflib.unified_diff(old.read_text(encoding='utf-8').splitlines(True),(ROOT/name).read_text(encoding='utf-8').splitlines(True),fromfile=name+' (before)',tofile=name+' (after)'))
with (OUT/'scoped.diff').open('x',encoding='utf-8',newline='\n') as stream:stream.write(''.join(diff))
node='C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',PYTHONIOENCODING='utf-8')
commands=[('focused',[node,'--test','--test-reporter=tap','clients/xr_participant/tests/app.test.mjs']),
 ('javascript',[node,'--test','--test-reporter=tap',*map(str,sorted((ROOT/'clients/xr_gateway/tests').glob('*.mjs'))),*map(str,sorted((ROOT/'clients/xr_participant/tests').glob('*.mjs')))]),
 ('project',[sys.executable,'tools/validate_project.py']),('usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
 ('unittest',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,command in commands:
    began=time.monotonic();log=OUT/(name+'-final.log')
    with log.open('xb') as stream:process=subprocess.run(command,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    row=dict(name=name,command=command,exit=process.returncode,seconds=round(time.monotonic()-began,3),log=log.name,sha256=sha(log))
    results.append(row);(OUT/'results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8');print(json.dumps(row),flush=True)
after=checkpoint();assert before==after;assert preservation==preserved();save('checkpoint-after.json',after)
save('comparison.json',dict(source_files=51,changed_paths=sorted(ALLOWED),unaffected49_unchanged=True,validation_bytes_unchanged=True,checkpoint_sha256=sha(OUT/'checkpoint-after.json'),preservation=preservation,all_exits_zero=all(row['exit']==0 for row in results)))
raise SystemExit(0 if all(row['exit']==0 for row in results) else 1)
