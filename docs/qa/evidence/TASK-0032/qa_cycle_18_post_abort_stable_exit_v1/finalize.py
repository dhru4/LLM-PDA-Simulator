from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3];H=E/'qa_cycle_18/post_abort_stable_exit_v1';sys.path.insert(0,str(H));sys.path.insert(0,str(ROOT))
import source_expectations_confirm as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (OUT/'sealed_hashes.json').exists()
source=o.snapshot();assert not source['mismatches'];pres=o.preservation();assert not pres['failures'];save('preservation_final.json',pres)
history=[];total=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 if seal.parent==OUT:continue
 entries=read(seal)
 for n,h in entries.items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n)==h
 total+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert total==4492;save('history_final.json',{'entries':total,'seals':history,'mismatches':[]})
assert sha(H/'freeze.json')=='619683c91d1011d19056b14356304c17c80164c66d2a8ed714d389db29e0314d';assert all(sha(H/n)==v for n,v in read(H/'freeze.json')['files'].items())
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json');assert before['source']==after['source']==source and before['static_pins']==after['static_pins']
assert read(OUT/'exit.json')=={'code':0,'natural':True};assert read(OUT/'supervisor_cleanup.json')['passed'];assert read(OUT/'credentials_cleanup.json')['all_absent'];assert not read(OUT/'listeners_after.json');assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert all(x['passed'] for x in checks)
quality=read(OUT/'observer_quality.json');assert quality['sample_count']==quality['written_samples'] and not quality['failed'] and not quality['sample_overflow']
assert read(OUT/'quit.json')['trials']==0 and read(OUT/'phase_final.json')=={'phase':'running_exit','trials':0,'confirmation_accepted':False}
journal=[json.loads(x) for x in (OUT/'command_journal.ndjson').read_text().splitlines()];assert len(journal)==1 and journal[0]['schema']=='llmpda_xr_command_audit_v2' and 'command' not in journal[0] and 'phase' not in journal[0]
assert not list(OUT.glob('action_[0-9]*.json'));assert not (OUT/'running_exit_batch.json').exists()
assert read(OUT/'native_admission.json')['passed'] and read(OUT/'package_admission_complete.json')['passed'] and read(OUT/'default_tls_ready.json')['default_certificate_hostname_verification']
cpfile=H/'phase_checkpoint_offline.json';cp=q.load_checkpoint(cpfile);assert not q.validate_checkpoint(cp)
for row in cp['checks']:
 fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])['digest']==fp['digest']
 for n,v in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==v
save('final_comparison.json',{'source':source,'static_count':len(after['static_pins']),'helpers':27,'source_and_static_unchanged':True,'profile_before':before['profile'],'profile_after':after['profile'],'historical_drift':'UNKNOWN','restore_or_exclusion':False,'history_entries':total,'offline_validator_errors':[],'all_offline_fingerprints_eligible':True,'cleanup':read(OUT/'supervisor_cleanup.json'),'natural_exit':read(OUT/'exit.json'),'credentials_absent':True,'listeners_absent':True,'Dproof_absent':True,'native_checks':len(checks),'observer_quality':quality})
verdict={'scope':'INCOMPLETE','status':'OPERATOR_WAIT_NOT_EXECUTED','full_Task7_verdict':'NO_PASS','new_product_failure':False,'trials':0,'participant_actions':0,'post_tor_gate_invoked':False,'native_and_TLS_setup':'SCOPED_PASS','owned_cleanup':'SCOPED_PASS','regular_cycle':18,'routed_QA_label':19,'retry_authorized_by_this_receipt':False,'current_focus_error':'NOT_RETESTED','historical_stale_ABORT':'PRESERVED_UNKNOWN_NOT_RELABELED'};save('verdict.json',verdict)
save('operator_wait_checkpoint.json',{'task':'TASK-0032','status':'INCOMPLETE_PENDING_FRESH_MANUAL_ENROLLMENT','source':source,'recipe_sha256':sha(H/'recipe.json'),'helper_freeze_sha256':sha(H/'freeze.json'),'offline_checkpoint_sha256':sha(cpfile),'verdict':verdict,'actual_native_ready':read(OUT/'native_ready.json'),'owned_identity':read(OUT/'ownership.json'),'current_profile':after['profile'],'resume_boundary':'New exact Root current-profile/output admission and bounded lease/manual enrollment required; no old Done/proof reuse. Same focused stable postTOR setup then GEN2_CONFIRM_FOCUS; no new feature/test/production cycle.','cleanup_complete':True})
(OUT/'report.md').write_text(f'''# Stable-exit focused attempt: incomplete operator wait

Fresh manual enrollment did not arrive before the Root-approved00:12:20UTC safe cutoff. The enrollment tab was blanked and the owned runtime stopped with zero participant Connect/Enter/trials/IPC commands. The new post-TOR gate and target confirmation test were NOT_EXECUTED. No product failure, fixed-input claim or new cycle is inferred.

Scoped setup passed: accepted package79/native17/sole public service/cloudxr-webrtc/PID-owned49100 listener and default trusted TLS200. Kit13340/parent30132 then exited naturally0; strict identityguard and all parent finalizers passed. All{len(checks)} native setup/cleanup assertions passed;{quality['sample_count']} observations accepted/written with no failure/overflow. C ephemeral credentials and approved D proof absent; no listeners remain; persistent TLS preserved.

Source54/checkpoint2f2fc7f7.../static98/helper27/current dependencies and4492 prior sealed entries preserved. Existing validated offline12-row proof, including six new pure stable-helper cases, remains eligible; no tests rerun in this attempt. Profile before8946ee47... after{after['profile']['raw_sha256']}; three safe settings retained, other historical driftUNKNOWN/no restoration. Prior stale-ABORT FAIL and target input failure remain immutable and unproven fixed. No fullTask7PASS, no source/Git/research changes, no automatic restart.

Resume only on Root current-profile/output admission with a fresh finite session and genuine new manual enrollment. Reuse the unchanged eligible helper/offline/source evidence; continue only the same focused test and required setup.
''',encoding='utf-8')
save('sealed_hashes.json',{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),'profile_after':after['profile']['raw_sha256'],**{n:sha(OUT/n) for n in ('sealed_hashes.json','report.md','verdict.json','operator_wait_checkpoint.json','final_comparison.json')}}))
