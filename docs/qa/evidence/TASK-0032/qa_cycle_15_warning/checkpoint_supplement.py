import sys,json,copy,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[4];sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');template=next(r for r in cp['checks'] if r['check_id']=='T32-unittest')
for cid,log,scope in [('T32-warning-unit8','focused.log','8 executed visual presentation/view lifetime unit cases'),('T32-composition-unit24','composition.log','24 executed composition cases')]:
 row=copy.deepcopy(template);row.update(check_id=cid,scope=scope,evidence={log:sha(OUT/log)});cp['checks'].append(row)
h=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_15/native_warning_helper_r2';r=read(OUT/'helper16_result.json');fp=q.fingerprint(ROOT,[str((h/n).relative_to(ROOT)).replace('\\','/') for n in ('observation.py','native_observer.py','test_observation.py','recipe.json','freeze.json')],r)
row=copy.deepcopy(template);row.update(check_id='T32-warning-helper16',scope='16 independently executed helper cases; no native quality claim',fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=r,evidence={'helper16.log':sha(OUT/'helper16.log'),'helper16_result.json':sha(OUT/'helper16_result.json')});cp['checks'].append(row)
cp.update(first_failed_tier=None,underlying_cause=None,overall_Task7_verdict=None)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_offline_complete.json',cp)
print(sha(OUT/'phase_checkpoint_offline_complete.json'))
