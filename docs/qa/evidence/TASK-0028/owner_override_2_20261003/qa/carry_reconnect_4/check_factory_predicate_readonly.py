"""Isolated expected-byte predicate check against preserved completed evidence.

No native/production imports or source mutation. Runs only assignment/for/check
nodes from the NEW QA comparison block, never the native entry/control sequence.
"""
import ast,copy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'carry_reconnect_2/runs/20261004T031648652801Z-8151e776b29f4bf8b6b80397c8171688/source_failure.json'
saved=json.loads(OLD.read_text())
tree=ast.parse((HERE/'meta_visible_probe.py').read_text(encoding='utf-8'))
run=next(n for n in tree.body if isinstance(n,ast.AsyncFunctionDef) and n.name=='run')
body=next(n for n in run.body if isinstance(n,ast.Try)).body
def named_assign(n,name):return isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)
a=next(i for i,n in enumerate(body) if named_assign(n,'expected_texts'))
b=next(i for i,n in enumerate(body) if named_assign(n,'factory_ok'))
selected=body[a:b+1]
assert all(isinstance(n,(ast.Assign,ast.For)) for n in selected)
assert not any(isinstance(n,(ast.Await,ast.Import,ast.ImportFrom)) for node in selected for n in ast.walk(node))
code=compile(ast.Module(body=selected,type_ignores=[]),'isolated_NEW_expected_byte_predicate','exec')
root_path=next(iter(saved['before_texts']))
class Layer:realPath=root_path
class Stage:
    def GetRootLayer(self):return Layer()
def check(name,value,observed):
    if not value:raise AssertionError(name)
def evaluate(facts,texts):
    scope={'Path':Path,'stage':Stage(),'opened_facts':saved['before'],'opened_texts':saved['before_texts'],'factory_facts':facts,'factory_texts':texts,'check':check}
    exec(code,scope)
    return scope['factory_ok']
rows=[]
rows.append({'name':'preserved_exact_four_zero_additions','passed':evaluate(saved['current'],saved['current_texts']) is True})
changed=copy.deepcopy(saved['current_texts']);changed[root_path]=changed[root_path].replace('float physxVehicleController:brake = 0','float physxVehicleController:brake = 1')
rows.append({'name':'reject_nonzero_default','passed':evaluate(saved['current'],changed) is False})
changed=copy.deepcopy(saved['current_texts']);changed[root_path]+='\n'
rows.append({'name':'reject_any_other_byte_change','passed':evaluate(saved['current'],changed) is False})
changed=copy.deepcopy(saved['current']);changed['iso']['composed']=101.0
rows.append({'name':'reject_ISO_change','passed':evaluate(changed,saved['current_texts']) is False})
changed=copy.deepcopy(saved['current']);changed['edit_target']='unexpected'
rows.append({'name':'reject_edit_target_change','passed':evaluate(changed,saved['current_texts']) is False})
result={'status':'PASS' if all(r['passed'] for r in rows) else 'FAIL','scope':'NEW QA predicate only; no candidate tests/native execution','checks':rows,'prior_preparation_error':"Unused carry_reconnect_3 file write failed cp1252 UnicodeEncodeError for arrow; preserved partial file and corrected new successor UTF8. Cost0; never launched."}
(HERE/'factory_predicate_selfcheck.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
if result['status']!='PASS':raise SystemExit(1)
