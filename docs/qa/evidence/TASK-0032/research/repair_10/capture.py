"""Static source/document receipts only. Does not execute installed vendor code."""
from pathlib import Path
import ast,hashlib,json,urllib.request
ROOT=Path(__file__).resolve().parents[6];OUT=Path(__file__).resolve().parent
def info(p):
    b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
cp=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_09/checkpoint-after.json'
expected=json.loads(cp.read_text())['files']
assert len(expected)==51 and all(info(ROOT/k)['sha256']==v['sha256'] for k,v in expected.items())
core=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312')
usd=core.parent/'omni.usd-1.18.0+00c488ae.wx64.r.cp312'
paths=[core/'omni/kit/xr/core/scripts/xr_class_wrappers'/n for n in ['xrsettings_class_wrapper.py','xrprofile_class_wrapper.py','xrcore_class_wrapper.py']]
paths += [core/'include/omni/kit/xr/tokens/XRTokens.h',core/'omni/kit/xr/core/scripts/xr_components/xr_ar_settings_component.py',usd/'omni/usd/_usd.pyi',usd/'omni/usd/__init__.py']
texts={str(p):p.read_text(encoding='utf-8') for p in paths}
values=next(ast.literal_eval(n.value) for n in ast.parse((ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='VALUES' for x in n.targets))
combined='\n'.join(texts.values())
tokens=[{'token':'persistent/system/openxr/runtime','public_source_literal_present':'persistent/system/openxr/runtime' in combined}]
for key in values:
    token='profile/gui/layers' if key=='gui/layers' else 'profile/persistent/'+key
    tokens.append({'token':token,'public_source_literal_present':token in combined})
log=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_9/browser_run/kit.log'
safe_lines=[{'line':i+1,'text':s} for i,s in enumerate(log.read_text(errors='replace').splitlines()) if ('World0' in s or 'Successfully registered CloudXR' in s)]
urls=['https://openusd.org/release/api/class_sdf_layer.html',
 'https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.18.0/omni.usd/omni.usd.UsdContext.html',
 'https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.18.0/omni.usd/omni.usd.StageState.html']
docs=[]
for url in urls:
    try:
        with urllib.request.urlopen(url,timeout=20) as r:b=r.read(2*1024*1024+1)
        assert len(b)<=2*1024*1024
        docs.append({'url':url,'bytes':len(b),'raw_html_sha256':hashlib.sha256(b).hexdigest()})
    except Exception as e:docs.append({'url':url,'retrieval_error_name':type(e).__name__})
selected=['docs/qa/evidence/TASK-0032/qa_cycle_9/browser_run/media_before_scene.json',
 'docs/qa/evidence/TASK-0032/qa_cycle_9/browser_run/native_observer.py',
 'docs/qa/evidence/TASK-0032/qa_cycle_8/browser_run/browser/media_failure.json',
 'docs/qa/evidence/TASK-0032/research/repair_09/observations.json',
 'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py',
 'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py',
 'tools/serve_xr_participant.py','tests/test_xr_interface_composition.py','tests/test_xr_interface_web_host.py']
data={'task':'TASK-0032','cycle':10,'no_native_browser_or_production_edit':True,
 'checkpoint':{'path':str(cp.relative_to(ROOT)),**info(cp)},'source_51_unchanged':True,
 'inputs':{k:info(ROOT/k) for k in selected},'installed_public_source_hashes':{str(p):info(p) for p in paths},
 'plan_token_inventory':tokens,'plan_resolution_limit':'Public XRSettings delegates location mapping to compiled implementation. No vendor binding executed; exact per-token runtime readback remains fresh QA evidence, not inferred from Python fixtures.',
 'stage_state_stub_lines':[s for s in texts[str(usd/'omni/usd/_usd.pyi')].splitlines() if 'get_stage_state' in s or ('OPENED' in s and 'ClassVar' in s)],
 'retained_kit_log':{'path':str(log.relative_to(ROOT)),**info(log),'selected_lines':safe_lines},
 'official_documents':docs,'reproduction':info(OUT/'startup-reproduction.json')}
(OUT/'observations.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'observations':info(OUT/'observations.json'),'source_51_unchanged':True,'tokens':tokens,'docs':docs},indent=2))
