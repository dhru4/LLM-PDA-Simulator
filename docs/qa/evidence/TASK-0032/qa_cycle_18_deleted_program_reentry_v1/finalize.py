from pathlib import Path
import json,sys,hashlib,copy
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3];H=E/'qa_cycle_18/deleted_program_reentry_v1'
sys.path.insert(0,str(H));import source_expectations_restore as o
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=o.snapshot();assert not source['mismatches']
pres=o.preservation();assert not pres['failures'];save('preservation_final.json',pres)
history=[];count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 if seal.parent==OUT:continue
 entries=read(seal)
 for p,h in entries.items():
  path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
  assert sha(path)==h,str(path)
 count+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'count':len(entries)})
assert count==4076
save('history_final.json',{'files_verified':count,'seals':history,'mismatches':[]})
assert sha(H/'freeze.json')=='893fa7357d16dfe090bec185880bfa0a2a734f20972a339a74394e6f009b23e3'
assert all(sha(H/n)==v for n,v in read(H/'freeze.json')['files'].items())
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json')
assert before['static_pins']==after['static_pins'] and before['source']==after['source']==source
assert read(OUT/'exit.json')=={'code':0,'natural':True}
assert read(OUT/'supervisor_cleanup.json')['passed'] and not read(OUT/'listeners_after.json')
assert read(OUT/'credentials_cleanup.json')['all_absent']
assert not Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert all(v['passed'] for v in checks)
quality=read(OUT/'observer_quality.json');assert not quality['failed'] and not quality['sample_overflow'] and quality['sample_count']==quality['written_samples']
assert not list(OUT.glob('action_*.json'))
save('final_comparison.json',{'source':source,'static_count':len(after['static_pins']),'static_pins_unchanged':True,'profile_before':before['profile'],'profile_after':after['profile'],'safe_settings_equal':before['profile']['settings']==after['profile']['settings'],'other_profile_drift':'UNKNOWN','native_natural_exit':0,'parent_exit':0,'listeners_empty':True,'C_credentials_absent':True,'D_proof_absent':True,'persistent_TLS_untouched':True,'native_checks_passed':len(checks),'observer_quality':quality})
cpfile=H/'phase_checkpoint_offline.json';cp=q.load_checkpoint(cpfile)
cp.update(verdict='FAIL',classification='NOT_EXECUTED_MANUAL_ENROLLMENT',runtime='INCOMPLETE_OPERATOR_WAIT',overall_Task7_pass=False,prior_offline_checkpoint={'path':str(cpfile.relative_to(ROOT)),'sha256':sha(cpfile)},remaining=['Current repaired ABORTED generation2 actual Connected/stream_started/BOTH decoded','Current COMPLETE generation3 actual Connected/stream_started/BOTH decoded','Final stopped native-profile loss/browser input cleanup','Final required runtime security/confidence union'],source_checkpoint_sha256=o.CHECKPOINT_SHA)
cp['checks'].append({'check_id':'T32-current-setup-cleanup','status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['native_setup_cleanup'],'dependencies':['current_profile','current_source','frozen_helper'],'valid':True,'invalidation_reason':None,'scope':'Package79/settings17/sole service/default TLS and normal owned shutdown only; no browser acceptance','evidence':{str((OUT/n).relative_to(ROOT)):sha(OUT/n) for n in ['native_package_admission.json','native_admission.json','default_tls_ready.json','native_checks.json','exit.json','supervisor_cleanup.json','credentials_cleanup.json','observer_quality.json']}})
q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
verdict={'verdict':'FAIL','classification':'NOT_EXECUTED_MANUAL_ENROLLMENT','product_defect_observed':False,'runtime':'INCOMPLETE_OPERATOR_WAIT','connects':0,'xr_entries':0,'trials':0,'commands':0,'fresh_Done_received':False,'cleanup':'PASS','native_exit':0,'parent_exit':0,'regular_cycle':17,'automatic_retry':False,'full_Task7_pass':False}
save('verdict.json',verdict)
save('operator_wait_checkpoint.json',{'state':'INCOMPLETE_OPERATOR_WAIT','checkpoint_sha256':sha(OUT/'phase_checkpoint_final.json'),'helper_freeze_sha256':sha(H/'freeze.json'),'source_checkpoint_sha256':o.CHECKPOINT_SHA,'resume_boundary':'A future explicitly admitted fresh bounded session/manual enrollment is required. Do not reuse prior Done or credentials. Eligible offline and historical scoped proofs remain preserved.','new_runtime_authorized':False,'profile_after':after['profile'],'verdict':verdict})
(OUT/'report.md').write_text(f'''# Incomplete — manual enrollment not received

Overall QA FAIL / NOT_EXECUTED_MANUAL_ENROLLMENT; no new product failure observed. The fresh manual Done did not arrive with enough remaining time for the complete admitted two-trial/three-generation flow and cleanup reserve. The enrollment tab was closed to about:blank and normal stop requested. Zero participant Connect, XR entry, snapshot action, world command or trial occurred. No renewal/relaunch/retry.

Scoped setup/cleanup PASS: package79, settings17, sole public service and verified HTTPS200; {len(checks)} native checks all pass. Kit28928 natural exit0; parent28164 exit0 with unchanged strict identity guard. Media/view/gateway/claim released, XR inactive, stage closed, owned listeners absent. All matching C credentials and approved D proof removed; persistent TLS/owner processes preserved. {quality['sample_count']} accepted samples equal written samples, no failure/overflow; full NDJSON retained despite bounded ring overwrites.

Current source54/static93/frozen42 helper files and all4076 prior sealed entries verified exact; protected/accepted data and refs preserved. Profile before {before['profile']['raw_sha256']} -> after {after['profile']['raw_sha256']}; three safe settings equal, unrelated drift UNKNOWN and no exclusions/restoration. Offline fresh63JS/24composition/517Python/console9/runningExit4 and four objective reused phases remain eligible; unchanged cleanup/phase guard preserved. No production tests replayed during this runtime.

The deleted-program fix has offline coverage but no fresh browser runtime repair proof. Required ABORTED generation2, COMPLETE generation3, final stopped profile loss/input disposal and final runtime confidence remain NOT_EXECUTED. Prior scoped running EXIT, native Meta text/audio, warning/desktop/protocol/audit/security evidence remains historical with its original limitations; no full Task7 PASS. Same regular cycle17, no new cycle or implementation recommendation from operator wait.
''',encoding='utf-8')
save('sealed_hashes.json',{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),**{n:sha(OUT/n) for n in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint_final.json','operator_wait_checkpoint.json']}}))
