"""Independent file-only preservation/source admission; no native calls."""
import hashlib,json,runpy
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ns=runpy.run_path(str(HERE/'run_tier1_scale_override2.py'))
ns['scope'].__globals__['OUT']=HERE
ns['scope']('scope_before_scale_native.json')
authority=json.loads((HERE.parent/'prior_task3_snapshot.json').read_text(encoding='utf-8-sig'))
rows=[{'path':r['path'],'expected':r['sha256'],'actual':sha(Path(r['path']))} for r in authority['files']]
failed=[r['path'] for r in rows if r['expected']!=r['actual']]
assert len(rows)==1259 and not failed,failed
rel=Path('app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py')
before=(HERE.parent/'before_source'/rel).read_bytes();after=(ROOT/rel).read_bytes()
assert sha(ROOT/rel)=='efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5'
assert before.replace(b'"scale/relative": False',b'"scale/relative": True',1)==after
(HERE/'prior1259_and_exact_adapter_admission.json').write_text(json.dumps({'count':1259,'failed':failed,'rows':rows,'adapter_exact_single_boolean_delta':True},indent=2),encoding='utf-8')
print('1259 history +1273 protected +230 prior +9 current source matches; adapter exact single boolean delta')
