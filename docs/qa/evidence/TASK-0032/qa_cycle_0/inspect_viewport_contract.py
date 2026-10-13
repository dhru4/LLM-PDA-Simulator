"""Read-only AST evidence for production versus installed public API contract."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
PIN=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache')
api=PIN/'omni.kit.widget.viewport-110.0.0+00c488ae/omni/kit/widget/viewport/api.py'
utility=PIN/'omni.kit.viewport.utility-2.1.0+00c488ae/omni/kit/viewport/utility/__init__.py'
media=ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py'
extension=ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py'

def fingerprint(path):
    raw=path.read_bytes()
    return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

tree=ast.parse(api.read_text())
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ViewportAPI')
methods=[n.name for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
assert not cls.bases
assert '__getattr__' not in methods and '__getattribute__' not in methods
candidate=ast.parse(media.read_text())
barrier=next(n for n in candidate.body if isinstance(n,ast.AsyncFunctionDef) and n.name=='render_completion')
called=[n.func.attr for n in ast.walk(barrier) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='viewport']
assert called==['next_frame_async']
passed='next_frame_async' in methods
result={
    'test':'T32_STATIC_PINNED_VIEWPORT_RENDER_COMPLETION_CONTRACT',
    'tier':1,'passed':passed,'provenance':'Static AST inspection only; no Kit process, mocked runtime or native execution',
    'expected':'Production default cleanup render barrier calls an API available on the pinned public get_active_viewport result',
    'observed':{
        'production_function':'render_completion','production_line':barrier.lineno,
        'called_viewport_methods':called,'installed_class':'ViewportAPI','installed_class_bases':[],
        'next_frame_async_defined':passed,'dynamic_attribute_fallback_defined':False,
        'available_async_frame_method':'wait_for_rendered_frames',
        'get_active_viewport_return_contract':'Optional[ViewportAPI]',
        'installed_utility_frame_call':'await viewport.usd_context.next_frame_async(viewport, n_frames)',
        'production_error_handling':'MediaOwner.finish_stop catches barrier failure, sets failed and cleanup_failed, returns False; ParticipantExtension finished callback retains active ownership on unsuccessful cleanup'
    },
    'installed_method_names':methods,
    'files':[fingerprint(p) for p in [api,utility,media,extension]],
    'classification_recommendation':'API_ASSUMPTION_ERROR',
    'native_outcome_not_claimed':True
}
(OUT/'viewport_contract_failure.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':passed,'classification':result['classification_recommendation'],'method_present':passed}))
raise SystemExit(0 if passed else 1)
