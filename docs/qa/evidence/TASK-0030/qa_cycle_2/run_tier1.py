import hashlib,json,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[5];OUT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
manifest=next((ROOT/'docs/tasks/active').glob('TASK-0030*'))
anchor=pathlib.Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task30-xr5-preqa-anchor.json')
gate=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(manifest),approved_anchor=anchor,expected_anchor_digest='2f468625d90d428190e043a040d6a6ef36cbc293c56066ab0e7beaab0ddf1eb1')
(OUT/'pre_qa_independent.json').write_text(json.dumps(gate,indent=2));assert gate['result']=='PRE_QA_READY'
path=OUT.parent/'implementation/checkpoint-after-02.json';assert hashlib.sha256(path.read_bytes()).hexdigest()=='01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268'
c=json.loads(path.read_text());assert len(c['files'])==19
for path,entry in c['files'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==entry['sha256'],path
(OUT/'source_checkpoint_before.json').write_text(json.dumps(c,indent=2))
commands=[('validate_project',[sys.executable,'tools/validate_project.py']),('validate_usd_paths',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest_full',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build_extension',[sys.executable,'tools/build_extension.py']),('javascript',['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe','--test','clients/xr_gateway/tests/gateway.test.mjs','clients/xr_gateway/tests/participant.test.mjs'])]
results=[]
for name,command in commands:
 start=time.time()
 with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:r=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 results.append(dict(name=name,command=command,exit_code=r.returncode,seconds=time.time()-start));(OUT/'tier1.json').write_text(json.dumps(results,indent=2));print(name,r.returncode,flush=True)
 if r.returncode:sys.exit(r.returncode)
