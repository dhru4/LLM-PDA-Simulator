"""Read-only confirmation of the state mismatch found by native smoke."""
import hashlib, importlib.util, json, pathlib, sys, types
ROOT=pathlib.Path(__file__).resolve().parents[5]
OUT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'app_exts/llmpda.xr.gateway'))
# Import pure existing runtime types without executing the Kit extension package init.
pkg=types.ModuleType('llm_pda_simulator');pkg.__path__=[str(ROOT/'extension/llm_pda.simulator/llm_pda_simulator')]
sys.modules[pkg.__name__]=pkg
from llm_pda_simulator.platform_runtime import RuntimeState
from llmpda_xr_gateway.host import token
from llmpda_xr_gateway.protocol import STATES
rows=[{'enum_name':x.name,'actual_value':x.value,'gateway_token':token(x),'gateway_accepts':token(x) in STATES} for x in RuntimeState]
result={'scope':'Read-only diagnosis of actual existing RuntimeState values; native smoke is separate evidence','states':rows,'accepted_state_count':sum(x['gateway_accepts'] for x in rows)}
(OUT/'state_contract_mismatch.json').write_text(json.dumps(result,indent=2))
assert result['accepted_state_count']==0
checkpoint=json.loads((ROOT/'docs/qa/evidence/TASK-0029/implementation/wss-r3/source-checkpoint.json').read_text())
assert all(hashlib.sha256((ROOT/x['path']).read_bytes()).hexdigest()==x['sha256'] for x in checkpoint['files'])
(OUT/'source_unchanged_after_qa.json').write_text(json.dumps({'all_23_unchanged':True,'files':checkpoint['files']},indent=2))
print('Actual RuntimeState: 0 of 10 accepted by gateway; all 23 candidate files unchanged.')
