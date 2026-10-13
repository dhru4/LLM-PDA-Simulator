import ast,json,subprocess,sys
from pathlib import Path
from offline import ROOT,OUT,save,sha,q,PYTHON,WS
import os
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=WS
receipt=json.loads((ROOT/'docs/qa/evidence/TASK-0032/research/repair01/public-api-receipt.json').read_text())
installed=[]
for row in receipt['installed_source_receipts'][:3]:
    p=Path(row['path']);assert sha(p)==row['sha256'];installed.append(row)
media=ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py'
tree=ast.parse(media.read_text());method=next(n for n in tree.body if isinstance(n,ast.AsyncFunctionDef) and n.name=='render_completion')
calls=[n for n in ast.walk(method) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='next_frame_async']
assert len(calls)==1 and isinstance(calls[0].func.value,ast.Name) and calls[0].func.value.id=='context'
assert ast.unparse(calls[0])=='context.next_frame_async(viewport, n_frames=2)'
usd=Path(installed[2]['path']).read_text();assert 'UsdContext.next_frame_async = _next_frame_async' in usd
assert 'async def _next_frame_async(self, viewport = None, n_frames: int = 1)' in usd
save('failed_contract_retest.json',{'result':'PASS_CURRENT','native':False,'installed_source_fingerprints':[{k:x[k] for k in ['path','sha256','bytes']} for x in installed],'candidate_sha256':sha(media),'exact_call':ast.unparse(calls[0])})
config=json.loads((ROOT/'docs/qa/qa_harness_config.json').read_text());registry=json.loads((ROOT/'docs/qa/class_a_patterns.json').read_text())
paths=['app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','tests/test_xr_interface_composition.py']
save('reuse_decision.json',{'harness_sha256':sha(ROOT/'tools/qa/qa_harness.py'),'eligibility':q.evaluate_eligibility({'class':'CLASS_C'},registry,paths,{},config['domain_paths']),'full_regression':q.full_regression_required(['architecture_boundary_change','major_schema_change','multiple_interacting_subsystems']),'result':'FRESH_FULL_APPLICABLE','reused_checks':[],'reasons':['Initial QA supplied raw offline receipts but no validated phase checkpoint/dependency map for unaffected reuse','Native/browser were NOT_EXECUTED','Changed production cleanup requires native proof; no prior runtime PASS exists for Task32']})
with (OUT/'composition_retest.log').open('w') as log:
    result=subprocess.run([str(PYTHON),'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=60)
save('composition_retest.json',{'exit':result.returncode,'native':False})
raise SystemExit(result.returncode)
