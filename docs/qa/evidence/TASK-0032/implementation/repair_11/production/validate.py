"""Scoped offline validation and exact source preservation; no native execution."""
import difflib,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[6]
ALLOWED={'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py'}
baseline=json.loads((OUT/'checkpoint-before.json').read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checkpoint():return dict(baseline=baseline['baseline'],files={name:dict(bytes=(ROOT/name).stat().st_size,sha256=sha(ROOT/name)) for name in baseline['files']})
def preserved():
    qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_10'
    assert sha(qa/'sealed_hashes.json')=='d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
    for name,digest in json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8')).items():assert sha(qa/name)==digest,name
    seals={'execution-sealed-hashes.json':'1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757','probe-v3-execution-seal.json':'4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d','probe-v4-execution-seal.json':'717a74aa5e605440d800be33cd8d7304fba96a806c2c28bc70ac663868c1a011'}
    for name,expected in seals.items():
        assert sha(OUT.parent/name)==expected
        for path,digest in json.loads((OUT.parent/name).read_text(encoding='utf-8')).items():assert sha(ROOT/path)==digest,path
    return dict(qa10_77_unchanged=True,v2_41_v3_50_v4_51_sealed_artifacts_unchanged=True)
def recover_previous(name):
    """Reconstruct prior source from immutable repair10 before+diff; verify exact SHA."""
    prior=OUT.parent.parent/'repair_10'
    original=(prior/(Path(name).name+'.before')).read_text(encoding='utf-8').splitlines(True)
    patch=(prior/'scoped.diff').read_text(encoding='utf-8')
    section=re.split(r'(?m)^--- ',patch.split('--- '+name+' (before)\n',1)[1],maxsplit=1)[0].splitlines(True)[1:]
    result=[];cursor=0;index=0
    while index<len(section):
        match=re.match(r'@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@',section[index])
        assert match
        start=int(match.group(1))-1;result.extend(original[cursor:start]);cursor=start;index+=1
        while index<len(section) and not section[index].startswith('@@ '):
            line=section[index];index+=1
            if not line.strip() and not line.startswith((' ','+','-')):continue
            if line.startswith(' '):assert original[cursor]==line[1:];result.append(original[cursor]);cursor+=1
            elif line.startswith('-'):assert original[cursor]==line[1:];cursor+=1
            elif line.startswith('+'):result.append(line[1:])
            else:raise AssertionError('patch_format')
    result.extend(original[cursor:]);text=''.join(result)
    candidates=[text.encode('utf-8'),text.replace('\n','\r\n').encode('utf-8')]
    raw=next(raw for raw in candidates if hashlib.sha256(raw).hexdigest()==baseline['files'][name]['sha256'])
    (OUT/(Path(name).name+'.before')).write_bytes(raw)
    return raw.decode('utf-8').replace('\r\n','\n')
before=checkpoint();assert {name for name in baseline['files'] if before['files'][name]!=baseline['files'][name]}==ALLOWED
preserved();raw=(json.dumps(before,sort_keys=True,indent=2)+'\n').encode();(OUT/'checkpoint-validation-start.json').write_bytes(raw)
diff=[]
for name in sorted(ALLOWED):
    old=recover_previous(name);new=(ROOT/name).read_text(encoding='utf-8')
    diff.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=name+' (before)',tofile=name+' (after)'))
(OUT/'scoped.diff').write_text(''.join(diff),encoding='utf-8',newline='\n')
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',PYTHONIOENCODING='utf-8')
commands=[('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v']),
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
comparison=dict(source_files=51,changed_paths=sorted(ALLOWED),unaffected48_unchanged=True,validation_bytes_unchanged=True,
    checkpoint_sha256=sha(OUT/'checkpoint-after.json'),preservation=preserved(),all_exits_zero=all(row['exit']==0 for row in results))
(OUT/'comparison.json').write_text(json.dumps(comparison,indent=2)+'\n',encoding='utf-8');print(json.dumps(comparison),flush=True)
raise SystemExit(0 if comparison['all_exits_zero'] else 1)
