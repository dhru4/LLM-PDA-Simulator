import json,hashlib,sys
from pathlib import Path
R=Path(__file__).resolve().parent;E=R.parent;B=R/'browser_run';ROOT=R.parents[4];sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(R/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
history=read(R/'history_before.json');count=0
for d,v in history.items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13','qa_cycle_16_resume3'} else 'sealed_hashes.json'
 assert sha(E/d/sn)==v['seal_sha256'];sealed=read(E/d/sn);assert all(sha(E/d/p)==h for p,h in sealed.items());count+=len(sealed)
assert count==2239
assert not read(B/'source_after.json')['mismatches'];assert not read(B/'preservation_after.json')['failures']
assert read(B/'package_admission_complete.json')['passed'] and read(B/'native_admission.json')['passed']
checks=read(B/'native_checks.json');bad=[x for x in checks if not x['passed']];assert len(bad)==1 and bad[0]['name']=='observer_evidence_quality'
assert not (B/'control-profile-arm.json').exists();profile=read(B/'control_profile.json');assert not profile['armed']
samples=[json.loads(line) for line in (B/'native_samples.ndjson').read_text().splitlines() if line.strip()]
assert samples and all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['trial_state']=='IDLE' and not x['logger_active'] for x in samples)
cleanup=read(R/'final_owned_cleanup.json');assert not cleanup['owned_processes'] and not cleanup['listeners'];assert cleanup['workspace_proof_absent'];assert read(B/'credentials_cleanup.json')['removed'];assert read(B/'https_shutdown.json')['returned'];assert read(B/'exit.json')['natural']
observations={'state':'ENROLLMENT_PENDING','verdict':None,'overall_qa_complete':False,'regular_cycle':15,'qa_unblock_attempt':16,'no_new_failure_or_cycle':True,'package_checks_passed':79,'native_admission':True,'native_check_passed_count':sum(x['passed'] for x in checks),'unarmed_quality_check_false':'Expected unexecuted quality gate on operator-wait cleanup, not a product defect','profile_armed':False,'browser_connect':'NOT_EXECUTED','warning_trial':'NOT_EXECUTED','sample_count':len(samples),'all_samples_empty_idle_no_events':True,'natural_kit_exit_code':read(B/'exit.json')['code'],'natural_clean_resource_release':True,'full_native_acceptance':False,'source54_exact':True,'prior_sealed_exact':count,'workspace_proof_removed_under_standing_owner_authorization':True,'ephemeral_credentials_removed':True,'persistent_TLS_unchanged':True,'cutoff_utc':'2026-10-09T21:33:15Z','last_observed_browser_url':'https://localhost:19444/participant/enroll','continuation':'Same QA-unblock16 after owner returns and Root coordinates fresh finite enrollment; independently revalidate source/helper/profile/dependencies and keep stereo-before-once-arm order. No automatic lease.'}
save('operator_wait_checkpoint.json',observations)
save('preservation_final.json',{'source':read(B/'source_after.json'),'prior2239_exact':True,'protected':read(B/'preservation_after.json')})
save('runtime_final_comparison.json',{'before':read(B/'dependency_before_launch.json')['profile'],'after':read(B/'dependency_after.json')['profile'],'native_reuse':False,'profile_exclusions':[]})
cp=read(R/'phase_checkpoint_offline.json');cp.update(state='ENROLLMENT_PENDING',verdict=None,classification=None,first_failed_tier=None,overall_qa_complete=False,partial_observations=observations)
source=read(B/'source_after.json');before=read(B/'dependency_before_launch.json');after=read(B/'dependency_after.json')
evidence={str(p.relative_to(R)):sha(p) for p in list(B.glob('*.json'))+[B/'native_samples.ndjson',R/'runtime_recipe_frozen.json',R/'final_owned_cleanup.json'] if p.is_file()}
facts=q.fingerprint(ROOT,list(source['sha256'])+[(B/p).relative_to(ROOT).as_posix() for p in read(R/'runtime_recipe_frozen.json')['files']],{'source_checkpoint':'db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60','recipe_sha256':sha(R/'runtime_recipe_frozen.json'),'runtime_before':before,'runtime_after':after,'evidence':evidence,'scope':'Fresh package and pre-enrollment native readiness only; no trial/active-quality/browser acceptance'})
for row in cp['checks']:
 if row['check_id'] in {'T32-warning_native_package_admission','T32-native_media_admission'}:
  row.update(status='PASS_CURRENT',valid=True,candidate=source,origin={'task':'TASK-0032','cycle':16,'commit':row['origin']['commit'],'attempt':'resume5'},fingerprint_facts=facts,dependency_facts={'before':before,'after':after},evidence=evidence,scope='Fresh package/pre-enrollment readiness subset only; raw profile drift prevents automatic future native reuse',invalidation_reason=None);row.pop('provenance',None)
assert not q.validate_checkpoint(cp);q.save_checkpoint(R/'phase_checkpoint_partial.json',cp)
(R/'report.md').write_text('''# QA-unblock16 resume5 — enrollment pending

The revised evidence writer completed package admission79/79; fresh native admission,17 media settings, same editor service, PID-owned49100 listener and default verified HTTPS passed. Eight eligible offline phases were independently reused, and14 exact unchanged helper tests were reused. No receipt was read until the completion marker was published.

The owner did not confirm enrollment before the planned21:33UTC cutoff; the browser remained on /participant/enroll. No participant Connect, XR browser entry, monitor arm, selection, PREPARE, START or scientific mutation occurred. Browser quality and warning acceptance remain NOT_EXECUTED. This is an incomplete operator wait, not a new production defect or QA repair cycle. No overall PASS/FAIL verdict is issued for this incomplete continuation.

Controlled cleanup closed the owned page, stopped the observer, released media/gateway/audit resources, stopped timeline and closed the unsaved stage. Kit exited naturally with code1 because the frozen observer correctly reports its unarmed quality gate as false; this does not establish full native acceptance. All other native checks passed. HTTPS shutdown returned, both owned PIDs and test listeners are absent. Exactmatching C credentials/configs and the approved D proof copy are gone; persistent TLS assets remain. Source54 and prior2239 sealed files remain exact. Full raw profile hashes and safe snapshots are preserved with no exclusions/native reuse.

Resume only when the owner returns, in a new unique directory with fresh finite credentials and revalidated source/helper/profile/dependency facts. Keep the corrected order: Connect and actual decoded stereo first, arm once30seconds, verify usable clean quality, then select/Prepare/one warning trial. No automatic lease or runtime retry is authorized by this checkpoint.
''',encoding='utf-8')
seal={p.relative_to(R).as_posix():sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='operator_wait_sealed_hashes.json'};save('operator_wait_sealed_hashes.json',seal)
print(json.dumps({'files':len(seal),'seal':sha(R/'operator_wait_sealed_hashes.json'),'report':sha(R/'report.md'),'checkpoint':sha(R/'phase_checkpoint_partial.json'),'operator_wait':sha(R/'operator_wait_checkpoint.json'),'samples':len(samples),'native_pass_count':sum(x['passed'] for x in checks)}))


