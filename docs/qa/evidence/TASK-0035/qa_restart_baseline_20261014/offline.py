import hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
os.environ['TMP']=os.environ['TEMP']='C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
EXT=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
p=EXT/'task35-restart-reliability-20261014-complete-preservation.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='009a8e81dc63798f0925b76d3640e79bf913884892e085fd3650f2465e9e5183'
b=json.loads(p.read_text(encoding='utf8'));changed=[n for n,h in b['protected_files'].items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h];assert not changed,changed
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==b['head']=='e3a8cf46954c83e4850311e64327fd55605ca451'
assert subprocess.check_output(['git','rev-parse','main'],text=True).strip()==b['main']
build=json.loads((ROOT/'dist/xr-demo/build-receipt.json').read_text(encoding='utf8'))
for row in build['bundled_launcher_sources']+build['external_sources']:assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
sha='992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447'
for exe in (ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe',Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')):assert exe.stat().st_size==12957390 and hashlib.sha256(exe.read_bytes()).hexdigest()==sha
g=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'),approved_anchor=EXT/'task35-xr8-restart-baseline-20261014-anchor.json',expected_anchor_digest='5132b7eeb1a7ce4ffd66d1283c6cd0a81a8a714fe57321f71002095fed378e8e')
(OUT/'pre_qa_independent.json').write_text(json.dumps(g,indent=2)+'\n',encoding='utf8');assert g['result']=='PRE_QA_READY'
prior=json.loads((ROOT/'docs/qa/evidence/TASK-0035/qa_hotspot_repair2/final_verdict.json').read_text(encoding='utf8'));assert prior['verdict']=='PASS' and prior['exe_sha256']==sha
for row in prior['independent_offline']:
 log=ROOT/'docs/qa/evidence/TASK-0035/qa_hotspot_repair2'/(row['check']+'.log');assert row['exit_code']==0 and hashlib.sha256(log.read_bytes()).hexdigest()==row['log_sha256']
subprocess.run([sys.executable,str(OUT/'qualify_public_flow.py')],check=True)
(OUT/'admission.json').write_text(json.dumps({'passed':True,'protected_files':len(b['protected_files']),'changed':changed,'exe_sha256':sha,'pre_qa':'91 PRE_QA_READY','prior_four_commands':'PASS_REUSED with exact source/dependency/build/evidence fingerprints','public_helper_sha256':hashlib.sha256((OUT/'public_flow.py').read_bytes()).hexdigest(),'source_baseline':b['head']},indent=2)+'\n',encoding='utf8')
print('Independent admission PASS: protected',len(b['protected_files']),'91 gate; unchanged four-command checkpoint PASS_REUSED; helper qualified',flush=True)
