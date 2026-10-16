import hashlib, json, pathlib, subprocess, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[5]
OUT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate
anchor=pathlib.Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task29-wss-r3-preqa-anchor.json')
expected='959119aa784dc14c087897a7deb53febea12ace532cf93ae80ea407e6d2d384f'
record=parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0029-xr-task-04-protocol-gateway.md')
gate=run_pre_qa_gate(ROOT,record,approved_anchor=anchor,expected_anchor_digest=expected)
(OUT/'pre_qa_independent.json').write_text(json.dumps(gate,indent=2))
assert gate['result']=='PRE_QA_READY',gate
checkpoint=json.loads((ROOT/'docs/qa/evidence/TASK-0029/implementation/repair_2/source-checkpoint.json').read_text())
for item in checkpoint['files']:
    assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
(OUT/'source_checkpoint_verified.json').write_text(json.dumps(checkpoint,indent=2))
commands=[('validate_project',[sys.executable,'tools/validate_project.py']),('validate_usd_paths',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest_full',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build_extension',[sys.executable,'tools/build_extension.py']),('js',['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe','--test','clients/xr_gateway/tests/gateway.test.mjs'])]
results=[]
for name,command in commands:
    start=time.time()
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:
        result=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    results.append(dict(name=name,command=command,exit_code=result.returncode,elapsed=time.time()-start))
    (OUT/'tier1.json').write_text(json.dumps(results,indent=2))
    print(name,result.returncode,flush=True)
    if result.returncode:sys.exit(result.returncode)


