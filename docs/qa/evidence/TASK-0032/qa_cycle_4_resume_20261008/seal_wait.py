import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_final_wait.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final_wait.json',preserve)
history={}
for name in ('qa_cycle_0','qa_cycle_1','qa_cycle_2','qa_environment_resume_20261007','qa_cycle_3','qa_cycle_4'):
    base=OUT.parent/name;seal=read(base/('operator_wait_sealed_hashes.json' if name=='qa_cycle_4' else 'sealed_hashes.json'));bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad;history[name]={'count':len(seal),'mismatches':bad}
o.save('history_final_wait.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json');assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert read(RUN/'credentials_cleanup.json')['removed'] and read(RUN/'proof_copy_cleanup.json')['removed']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
log=(RUN/'kit.log').read_text(errors='replace');assert not any(x in log for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh current public stage/frame/same-service readiness and natural owned cleanup, no browser/trial/media acceptance'}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke');row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':4,'continuation':'owner enrollment resume20261008'},candidate=source,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=meta,evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()})
cp.update(overall_qa_complete=False,cycle_state='INCOMPLETE_OPERATOR_ENROLLMENT',failure_classification=None,automatic_relaunch_authorized=False,remaining_extra_cycles_consumed_by_wait=0,operator_handoff={'stop':read(RUN/'stop.json'),'natural_exit':ex,'cleanup':cleanup,'credentials_removed':True,'browser_xr_commands_executed':False,'meta_input_executed':False})
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_enrollment_wait.json',cp)
o.save('checkpoint_wait_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_enrollment_wait.json')})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Same QA cycle4 enrollment resume — incomplete (2026-10-08)

Independent gate105/source51/history22/63/131/88/49/94 exact. Offline5 explicitly
PASS_REUSED; prior raw-profile drift retained without exclusions. Fresh current
stage/frame/same-service readiness and natural cleanup15 passed (Kit3100/parent19612).
Trusted normal Chrome enrollment page opened; authorized proof delivered by Root.
Owner entry remained pending through17:12UTC bounded stop; no redirect, participant
Connect, XR entry, selection/lifecycle or Meta input. No source/product defect inferred.

Kit/HTTPS naturally exited0; no errors, stage unsaved, owned resources/listeners
absent, no kills. Matching temporary proof and private ephemeral configs/proof
removed; persistent TLS trust untouched; browser tab closed. No final verdict and
no cycle5 consumed for waiting. Remaining browser/Meta/IWER/media/native edge and
confidence NOT_EXECUTED. Currentcycle4 remains resumable after immediate owner
manual-entry coordination, without automatic relaunch. Evidence:
qa_cycle_4_resume_20261008/handoff.md, phase_checkpoint_enrollment_wait.json,
raw native logs and exact cleanup/source/history receipts. All older seals intact.

'''
assert '### Same QA cycle4 enrollment resume — incomplete (2026-10-08)' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_wait_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('operator_wait_sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='operator_wait_sealed_hashes.json'})
for name in ('handoff.md','phase_checkpoint_enrollment_wait.json','operator_wait_sealed_hashes.json'):print(name,o.sha(OUT/name))
