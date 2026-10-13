import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_operator_wait.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_operator_wait.json',preserve)
history={}
for name,receipt in read(OUT/'history_before.json').items():
    base=OUT.parent/name; sealname='operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008') else 'sealed_hashes.json'
    assert o.sha(base/sealname)==receipt['seal_sha256'];seal=read(base/sealname)
    bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad
    history[name]={'count':len(seal),'seal_sha256':receipt['seal_sha256'],'mismatches':bad}
o.save('history_operator_wait.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json')
assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert read(RUN/'credentials_cleanup.json')['removed'] and read(RUN/'temporary_proof_cleanup.json')['absent']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert not any(x in (RUN/'kit.log').read_text(errors='replace') for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh native readiness and natural shutdown; no owner enrollment or browser command'}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')]
fp=q.fingerprint(ROOT,paths,meta)
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke')
row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':5,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},candidate=source,reference=None,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=meta,evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()})
cp.update(overall_qa_complete=False,operator_wait=True,cycle_verdict=None,original_cycles_used=3,additional_cycles_used=2,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_operator_wait.json',cp)
o.save('checkpoint_operator_wait_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_operator_wait.json')})
o.save('operator_wait.json',{'cycle':5,'complete':False,'verdict':None,'reason':'Owner manual enrollment did not complete within bounded run; not a product test failure','five_offline_pass_current':True,'native_assertions':15,'browser_connect':'NOT_EXECUTED','meta_entry':'NOT_EXECUTED','native_exit':0,'resource_cleanup':True,'proof_removed':True,'source51_unchanged':True,'history_counts':{k:v['count'] for k,v in history.items()},'next_step':'Coordinate owner availability before fresh same-cycle endpoint in unique sibling directory; independently verify reuse, do not automatically repeat passed phases or regenerate a grant','no_sixth_cycle_authorized':True})
report='''# TASK-0032 QA5 partial operator handoff

Cycle5 remains incomplete; no overall verdict. Original3/3 plus owner additional2/2 are unchanged. No sixth cycle or automatic new grant is authorized.

Independent frozen gate READY105 and source51/checkpoint2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1 verified. All prior22/63/131/88/49/94/56/64 sealed artifacts unchanged. Five conservative offline fingerprints invalidated by the approved five-file repair; fresh484 Python/39 JavaScript and all four repository commands exited0. Exact before/after executable facts and raw logs retained; five PASS_CURRENT rows, no false reused result.

One bounded production HTTPS/Kit run: parent14928, Kit10404. Corrected parent public websockets12 preflight preceded construction. Default trusted TLS hostname/certificate validation200, public same-context two-frame barrier, sole editor-owned EMPTY service, protocol4 and all15 readiness/cleanup assertions PASS_CURRENT. No broad scientific-trial rerun. Current launch dependency bytes matched QA4 post-cleanup facts before launch; raw profile change during runtime remains explicit, with no exclusions. Old whole-phase smoke fingerprint was invalidated and its observations preserved.

Owner task tab882453092 was freshly navigated to normal /participant/enroll. Root delivered the approved one-use proof; QA never read auth input values or imported secrets. At18:18:20.738UTC the page remained at enrollment with empty public status; no successful redirect or owner Done was received. No participant Connect, XR entry, Meta activation/input, selection, PREPARE or lifecycle command executed. Native stayed EMPTY/IDLE/time0/event0/XRoff and journal remained header-only. No browser experience score assigned because the authenticated flow was not exercised.

At18:18:31.517UTC QA requested explicit owned clean stop before the780-second observer deadline;149.6865seconds remained on the grant. Native and parent exited naturally0. Stage closed unsaved, scene hash unchanged, claim/writer/workers/subscriptions released, no owned helpers/listeners remain and no processes were killed. Only matching external control.json/interface.json/enrollment-proof.txt and approved matching D: proof were deleted. Persistent local CA/cert/key/trust and owner processes/tab remain unchanged.

Remaining required Meta normal-route visual/head-look/pinch and finite diagnostic, separate IWER/decodednative stereo, native regression remainder, edge/security and confidence remain NOT_EXECUTED and block PASS. This is an operator-wait checkpoint, not a production failure. On owner return, Root must coordinate a fresh same-cycle endpoint/manual enrollment in a unique evidence directory and independently verify checkpoint reuse; do not rerun already-passed phases without concrete invalidation. The current proof no longer exists and cannot authenticate.
'''
(OUT/'operator_handoff.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA5 partial operator wait — 2026-10-08

Independent READY105/source51/prior seals verified. Approved browser repair invalidated
the five conservative offline fingerprints; fresh484 Python/39 JS/four commands passed.
Current native observer15 passed with natural Kit10404/HTTPS14928 exit0, default TLS,
same-context frame barrier and sole editor service EMPTY. Source and protected history
unchanged. Owner tab882453092 remained enrollment, public status empty, no authenticated
Connect/XR/command attempted. Explicit stop18:18:31UTC before bounded observer deadline,
grant149.69s remaining; all owned resources and matching ephemeral credentials removed,
persistent trust and owner tab/processes preserved. No product failure or cycle verdict.

Same final cumulative5 remains incomplete (original3/3 plus additional2/2). Saved
qa_cycle_5/phase_checkpoint_operator_wait.json and operator_handoff.md retain five fresh
offline phases and15 native assertions for independent reuse verification. All remaining
Meta/browser/IWER/media/native remainder/edge/confidence gates NOT_EXECUTED; no PASS or
automatic relaunch. Coordinate owner availability before a fresh same-cycle lease in a
new directory, preserving this evidence. No sixth cycle, source edit or Git action.

'''
assert '### Cumulative QA5 partial operator wait' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('operator_wait_sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='operator_wait_sealed_hashes.json'})
for name in ('operator_handoff.md','phase_checkpoint_operator_wait.json','operator_wait_sealed_hashes.json'):print(name,o.sha(OUT/name))
