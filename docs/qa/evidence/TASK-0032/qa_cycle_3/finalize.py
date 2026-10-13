import json,sys,os,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
history={}
for directory in ('qa_cycle_0','qa_cycle_1','qa_cycle_2','qa_environment_resume_20261007'):
    base=OUT.parent/directory;seal=read(base/'sealed_hashes.json');bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad
    history[directory]={'count':len(seal),'mismatches':bad}
o.save('history_final.json',history)
cleanup=read(OUT/'smoke/final_owned_cleanup_verified.json');credentials=read(OUT/'smoke/credentials_cleanup.json')
assert not cleanup['kit_processes'] and not cleanup['relevant_listeners'] and credentials['removed']
o.save('parent_environment_fact.json',{'XR_GATEWAY_WEBSOCKETS_PATH':os.environ.get('XR_GATEWAY_WEBSOCKETS_PATH'),'recorded_after_failure':True,'python_node':o.facts(),'installed_path_expected':o.WS,'no_secrets':True})
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke')
row.update(status='FAIL',valid=False,invalidation_reason='QA parent omitted installed websocket path; constructor import failed before server.start/Kit Popen',evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in (OUT/'smoke').rglob('*') if p.is_file()})
cp['checks'].append(dict(check_id='T32-meta_visual_selection',status='NOT_EXECUTED',origin={'task':'TASK-0032','cycle':3},candidate=source,reference=None,domains=['authority','task32_native','task32_browser'],dependencies=['browser','Meta','trusted deployment','native composition'],valid=False,invalidation_reason='Stop after Tier2 launch prerequisite failure'))
cp.update(verdict='FAIL',classification='TEST_ERROR',first_failed_tier=2,overall_qa_complete=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':3,'verdict':'FAIL','classification':'TEST_ERROR','first_failed_tier':2,'fresh_offline_phases':5,'python_tests':484,'javascript_tests':33,'native_process_started':False,'browser_actions':False,'meta_actions':False,'source51_unchanged':True,'history':history,'credentials_removed':True,'owned_processes_listeners_absent':True,'production_defect_indicated':False,'remaining':'native smoke, Meta/browser/IWER/media/full native remaining, edge/security, confidence'})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Final automatic QA cycle3 — FAIL (2026-10-07)

Independent READY105; source51 matches repair3 checkpoint35ddb73b…; fresh
JS33/Python484/project/USD/build all pass. Existing conservative fingerprints
invalidated the five offline phases solely for app.js/app.test.mjs.

Tier2 stopped before native launch: QA parent ParticipantServer constructor
raised ModuleNotFoundError:websockets at serve_xr_participant.py206/129.
Copied helper supplied the installed public dependency path only to its child;
the parent invocation omitted it. Classification recommendation TEST_ERROR,
not a demonstrated timer/product regression. No server.start, Kit Popen,
browser/Meta session, trial or retry occurred. Tier3/4/confidence NOT_EXECUTED.

Exact fresh ephemeral config/proof files removed, persistent CA/cert/key/trust
preserved. Elevated read-only cleanup proves no Kit process or19443/19444
listener; restricted inventory denial retained and its empty receipt invalidated.
No process kills, production edits or old evidence changes. Source51 and prior
22/63/131/88 sealed artifacts exact; protected baseline verified. Previous PASS
observations retained without waiving profile/ws provenance gaps.

Evidence: `docs/qa/evidence/TASK-0032/qa_cycle_3/report.md`, `verdict.json`,
`phase_checkpoint_final.json`, five raw offline logs and smoke failure/cleanup
receipts. Root alone routes the owner's newly authorized additional bounded
cycles; QA does not rerun inside this failed cycle.

'''
assert '### Final automatic QA cycle3 — FAIL' not in text
assert text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
