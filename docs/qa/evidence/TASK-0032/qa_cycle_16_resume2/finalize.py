import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;E=R.parent;B=R/'browser_run';P=E/'qa_cycle_16_resume'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(R/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert all(sha(P/p)==h for p,h in read(P/'sealed_hashes.json').items())
hist=read(P/'history_before.json');total=len(read(P/'sealed_hashes.json'))
for d,v in hist.items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
 assert sha(E/d/sn)==v['seal_sha256']; sealed=read(E/d/sn);assert all(sha(E/d/p)==h for p,h in sealed.items());total+=len(sealed)
assert not read(B/'source_after.json')['mismatches'];assert not read(B/'preservation_after.json')['failures']
cleanup=read(R/'final_owned_cleanup.json');assert not cleanup['owned_processes'] and not cleanup['listeners'];assert read(B/'credentials_cleanup.json')['removed'];assert read(B/'https_shutdown.json')['returned']
receipt=read(B/'native_package_admission.json');assert len(receipt['checks'])==71 and all(x['passed'] for x in receipt['checks'])
v={'verdict':'FAIL','classification_recommendation':'TEST_ERROR','scope':'QA package-admission receipt I/O; not full Task7','regular_cycle':15,'qa_unblock_attempt':16,'first_failed_tier':2,'failure':'PermissionError WinError5 in atomic Path.replace for native_package_admission.json; failure receipt attempted same writer and also failed before post_quit','last_durable_checks':71,'last_durable_passed':71,'remaining_package_checks':'NOT_EXECUTED_OR_NOT_DURABLY_RECORDED','native_observer':'NOT_EXECUTED','enrollment':'NOT_EXECUTED','warning_trial':'NOT_EXECUTED','production_defect_established':False,'cause':'Underlying Windows sharing/access cause UNKNOWN; concurrent supervisor/read-only QA readers are a hypothesis','external_cleanup':True,'natural_kit_exit':False,'forced_identity_verified':True,'https_shutdown_returned':True,'source54_exact':True,'prior_sealed_exact':total,'persistent_TLS_preserved':True}
save('verdict.json',v);save('preservation_final.json',{'source54_exact':True,'prior_sealed_exact':total,'protected':read(B/'preservation_after.json')})
save('runtime_final_comparison.json',{'before':read(B/'dependency_before_launch.json')['profile'],'after':read(B/'dependency_after.json')['profile'],'no_exclusions':True,'native_reuse':False})
cp=read(R/'phase_checkpoint_offline.json');cp.update(state='SCOPED_FAIL',verdict='FAIL',classification='TEST_ERROR',first_failed_tier=2,overall_qa_complete=False,qa_unblock_attempt=16,regular_cycle=15,executed_subsets=v);save('phase_checkpoint_final.json',cp)
(R/'report.md').write_text('''# Scoped QA-unblock16 resume2 — FAIL

The package helper durably recorded 71 passing checks, then failed while replacing its JSON receipt on Windows. The same writer failed while recording the exception, so bootstrap did not reach public post_quit. `console.log` records PermissionError / WinError5 at preflight.py atomic Path.replace, Checks.save/check and failure; this is a QA evidence-I/O failure, not a demonstrated simulator defect. Remaining package checks were not durably established. Native observer, enrollment, selection and warning trial were NOT_EXECUTED.

The exact underlying access/sharing operand remains UNKNOWN. Concurrent receipt reading is plausible but not proved. Proposed minimal correction: bounded retry for transient Windows replace denial, receipt reading that permits delete-sharing or avoids write contention, and public shutdown in an independent finally path even if diagnostic persistence fails. Preserve all strict package IDs, paths,42 hashes, peer/Kit checks and settings obligations. No retry occurred here and no production code changed.

After bounded failure observation, Kit27048 was forcibly terminated only after PID, creation time1791575302710, executable and parent24132 matched the owned launch receipt. Natural native shutdown did not pass. HTTPS finally returned; both owned processes and the three test listeners are absent. Exactmatching ephemeral configs/proof were removed; persistent TLS certificate/key/CA/trust remained. No owner process was killed.

The current declared raw profile4980ddd0… and all raw after facts are retained, with no exclusions or native reuse. Source54 and every prior sealed artifact passed final checks. Eight eligible offline phases and ten helper unit tests remain valid prior observations; this scoped FAIL does not replace their results or imply overall Task7 approval. Regular cycle15 remains unchanged under the owner’s QA-unblock exception.
''',encoding='utf-8')
seal={p.relative_to(R).as_posix():sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'};save('sealed_hashes.json',seal)
print(json.dumps({'files':len(seal),'prior_files':total,'seal':sha(R/'sealed_hashes.json'),'report':sha(R/'report.md'),'verdict':sha(R/'verdict.json'),'checkpoint':sha(R/'phase_checkpoint_final.json')}))
