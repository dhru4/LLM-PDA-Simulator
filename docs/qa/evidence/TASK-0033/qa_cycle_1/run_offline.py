import hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate
scratch = Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp')
os.environ.update(TMP=str(scratch), TEMP=str(scratch))
anchor = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task33-xr8-preqa-anchor.json')
gate = run_pre_qa_gate(ROOT, parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'), approved_anchor=anchor, expected_anchor_digest='ebc49a3cc74424446941acc7d8cc945da83fa484a1d4ecc99a79e5636552bcde')
(OUT/'pre_qa_independent.json').write_text(json.dumps(gate,indent=2)+'\n')
print('Independent gate:',gate['result'],flush=True)
assert gate['result']=='PRE_QA_READY'
external=anchor.parent/'task7_preservation_baseline.json'
assert hashlib.sha256(external.read_text().encode()).hexdigest()=='6d0a64c4465875d597fb9f2c9ad339b11e4f9ab617a342499e4b69b0e548345a'
baseline=json.loads(external.read_text())
changed=[name for name,digest in baseline['files'].items() if not (ROOT/name).is_file() or hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest]
main=subprocess.check_output(['git','rev-parse','main'],cwd=ROOT,text=True).strip()
preservation=dict(files=len(baseline['files']),changed=changed,main=main,passed=not changed and main=='ed505ed37ea917c95188d1f9576020e803150406')
(OUT/'preservation_initial.json').write_text(json.dumps(preservation,indent=2)+'\n')
assert preservation['passed'],preservation
receipt=json.loads((ROOT/'dist/xr-demo/build-receipt.json').read_text())
for row in receipt['bundled_launcher_sources']+receipt['external_sources']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
for exe in [ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe',Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')]:
    assert hashlib.sha256(exe.read_bytes()).hexdigest()=='a14e73a843fb4ac86e42b937d384b562a4e5b68b60c983fb6688ae26229fadd1'
results=[]
for label,args in [('project',['tools/validate_project.py']),('usd',['tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unit',['-m','unittest','discover','-s','tests','-v']),('build',['tools/build_extension.py'])]:
    t=time.time()
    with (OUT/(label+'.log')).open('wb') as stream:
        result=subprocess.run([sys.executable,*args],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
    results.append(dict(check=label,command=[sys.executable,*args],exit_code=result.returncode,seconds=time.time()-t))
    (OUT/'offline_results.json').write_text(json.dumps(results,indent=2)+'\n')
    print(label,result.returncode,round(time.time()-t,2),flush=True)
    if result.returncode: sys.exit(result.returncode)
