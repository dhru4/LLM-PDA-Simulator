import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_final_wait.json',source)
preservation=o.preservation();assert not preservation['failures'];o.save('preservation_final_wait.json',preservation)
history={}
for name in ('qa_cycle_0','qa_cycle_1','qa_cycle_2','qa_environment_resume_20261007','qa_cycle_3'):
    base=OUT.parent/name;seal=read(base/'sealed_hashes.json');bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad;history[name]={'count':len(seal),'mismatches':bad}
o.save('history_final_wait.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json');assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert read(RUN/'credentials_cleanup.json')['removed'] and read(RUN/'proof_copy_cleanup.json')['removed']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
log=(RUN/'kit.log').read_text(errors='replace');assert not any(x in log for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
cp=q.load_checkpoint(OUT/'phase_checkpoint_smoke.json');cp.update(overall_qa_complete=False,cycle_state='INCOMPLETE_OPERATOR_ENROLLMENT',failure_classification=None,automatic_relaunch_authorized=False,remaining_extra_cycles_consumed_by_wait=0,operator_handoff={'run':'meta','stop':read(RUN/'stop.json'),'natural_exit':ex,'cleanup':cleanup,'credentials_removed':True,'source':source,'native_idle_observed':True,'browser_xr_commands_executed':False,'meta_input_executed':False,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()}})
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_operator_wait.json',cp)
o.save('checkpoint_operator_wait_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_operator_wait.json')})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA cycle4 — partial checkpoint, manual enrollment pending

Independent READY105, source51 unchanged; exact harness/runtime fingerprints
permit five explicit PASS_REUSED offline phases from QA3 (484Python/33JS/four
commands). Corrected parent public websockets12 preflight passed before credentials.
Fresh minimal smoke15 passed, natural exit0 (Kit24320), no owned residual resources.

Normal production browser endpoint/Kit2788 reached readiness; trusted Chrome
enrollment page rendered. Owner manual entry remained unanswered through bounded
wait. No participant Connect, XR entry, select/lifecycle or Meta pinch executed.
Meta ready window was observed through approved native API, runtime unchanged.
Browser/Meta/IWER/media/native remaining/Tier4/confidence stay NOT_EXECUTED.

This is an unfinished cycle4 checkpoint, no final verdict and no product-failure
classification for manual waiting. No cycle5 dispatch or automatic grant refresh.
Kit/HTTPS naturally stopped0 before bounds; exact owned resources absent, stage
closed unsaved; matching temporary D proof and external configs/proof removed,
persistent TLS trust material retained. Browser tab closed. Source and historical
22/63/131/88/49 seals unchanged. Root must coordinate owner availability and fresh
manual enrollment before new unique browser run. Evidence qa_cycle_4/pending_handoff.md,
phase_checkpoint_operator_wait.json, native raw logs and cleanup/preservation receipts.

'''
assert '### Cumulative QA cycle4 — partial checkpoint' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_wait_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('operator_wait_sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='operator_wait_sealed_hashes.json'})
for name in ('pending_handoff.md','phase_checkpoint_operator_wait.json','operator_wait_sealed_hashes.json'):print(name,o.sha(OUT/name))
