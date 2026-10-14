import ast, hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT=Path.cwd(); OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest,run_pre_qa_gate
os.environ['TMP']=os.environ['TEMP']='C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task33-xr8-preqa-anchor.json')
gate=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'),approved_anchor=anchor,expected_anchor_digest='ebc49a3cc74424446941acc7d8cc945da83fa484a1d4ecc99a79e5636552bcde')
(OUT/'pre_qa_independent.json').write_text(json.dumps(gate,indent=2)+'\n'); assert gate['result']=='PRE_QA_READY'
baselinepath=anchor.parent/'task7_preservation_baseline.json'
assert hashlib.sha256(baselinepath.read_text().encode()).hexdigest()=='6d0a64c4465875d597fb9f2c9ad339b11e4f9ab617a342499e4b69b0e548345a'
baseline=json.loads(baselinepath.read_text())
changed=[n for n,h in baseline['files'].items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h]
main=subprocess.check_output(['git','rev-parse','main'],text=True).strip()
assert not changed and main=='ed505ed37ea917c95188d1f9576020e803150406'
repair=ROOT/'docs/qa/evidence/TASK-0033/implementation_repair_3'
source=json.loads((repair/'source-receipt.json').read_text())
for row in source['files']: assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
build=json.loads((ROOT/'dist/xr-demo/build-receipt.json').read_text())
for row in build['bundled_launcher_sources']+build['external_sources']: assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
expected='148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb'
for exe in (ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe',Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')): assert hashlib.sha256(exe.read_bytes()).hexdigest()==expected and exe.stat().st_size==12921979
oldbuild=json.loads((repair/'before-build-receipt.json').read_text())
assert build['external_sources'][1:]==oldbuild['external_sources'][1:]
assert build['bundled_launcher_sources'][0]==oldbuild['bundled_launcher_sources'][0]
prior=ROOT/'docs/qa/evidence/TASK-0033/qa_cycle_1'
results=json.loads((prior/'offline_results.json').read_text()); assert len(results)==4 and all(r['exit_code']==0 for r in results)
toc=ast.literal_eval((ROOT/'build/xr-demo/work/LLM-PDA-XR-Demo/Analysis-00.toc').read_text())
toc_text=str(toc)
for forbidden in ('interface-template.json','control-template.json','launcher.profile.json','.pem','.key','llmpda_xr_gateway','llm_pda_simulator'): assert forbidden not in toc_text,forbidden
buildpython=ROOT/'build/xr-demo-build-env/Scripts/python.exe'
result=subprocess.run([str(buildpython),str(ROOT/'tools/build_xr_demo_exe.py'),'--inspect-artifact','D:/ov/XR Demo/LLM-PDA-XR-Demo.exe'],capture_output=True,text=True,check=True)
inventory=json.loads(result.stdout); assert not inventory['missing_required_modules'] and not inventory['forbidden_modules']
(OUT/'bundle_inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
record=dict(gate='PRE_QA_READY',protected_files=len(baseline['files']),changed=changed,main=main,exe_sha256=expected,source_receipts_match=True,checks=[])
for row in results:
    label=row['check']; path=prior/(label+'.log')
    record['checks'].append(dict(check=label,state='PASS_REUSED',source_task='TASK-0033',source_cycle=1,source_commit='d7d791fe50f9b467a613b9a10db7fc0705ad678c',candidate_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),log=str(path),log_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),exit_code=0,reason='All protected baseline files and original external launcher sources unchanged; affected NEW runtime/bootstrap/launcher tests independently reexecuted in focused49 verified gate. Unchanged baseline normal test subset retains valid evidence. Actual installed inventory independently reexecuted. Full current566 check provenance additionally supplied by repair3 logs; no claim entire old full suite alone validates new code.'))
(OUT/'resume_integrity_and_reuse.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(dict(gate=gate['result'],protected=len(baseline['files']),pure_modules=inventory['pure_module_count'],missing=inventory['missing_required_modules'],forbidden=inventory['forbidden_modules'],reused_checks=4)))
