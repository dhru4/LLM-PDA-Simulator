from pathlib import Path
import sys,json,hashlib,copy
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3];H=E/'qa_cycle_18/deleted_program_reentry_resume1_v1'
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
 for p,h in entries.items():assert sha(ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p)==h
 count+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert count==4139;save('history_final.json',{'files_verified':count,'seals':history,'mismatches':[]})
assert sha(H/'freeze.json')=='dacc4fc2712d2cc89633c2147d1faced69407276eaa42df8e7eabf7fec6dc7c1'
assert all(sha(H/n)==v for n,v in read(H/'freeze.json')['files'].items())
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json')
assert before['static_pins']==after['static_pins'] and before['source']==after['source']==source
assert read(OUT/'exit.json')=={'code':0,'natural':True}
assert read(OUT/'supervisor_cleanup.json')['passed'] and not read(OUT/'listeners_after.json')
assert read(OUT/'credentials_cleanup.json')['all_absent']
assert not Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert all(v['passed'] for v in checks)
quality=read(OUT/'observer_quality.json');assert not quality['failed'] and not quality['sample_overflow'] and quality['sample_count']==quality['written_samples']
rows=[json.loads(x) for x in (OUT/'command_journal.ndjson').read_text().splitlines()];outcomes=[x for x in rows if x.get('phase')=='outcome'];counts={cmd:sum(x['command']==cmd and x['accepted'] is True for x in outcomes) for cmd in ('PREPARE','START','ABORT','RESET')}
assert counts=={'PREPARE':2,'START':1,'ABORT':1,'RESET':0}
assert read(OUT/'phase_final.json')['trials']==1
aborted=read(OUT/'boundary_aborted_reconnected_before.json');assert aborted['runtime_state']=='aborted' and not aborted['timeline'] and not aborted['logger_active'] and aborted['trials']==1
records=read(OUT/'console_generation2_decoded.json')['records'];streams=[x for x in records if x['record'].get('event')=='stream_started'];assert len(streams)==2 and all(x['record']['sdk_state']=='Connected' and x['record']['stream_started'] for x in streams)
last=read(OUT/'native_current.json');assert last['runtime_state']=='armed' and last['trial_state']=='READY' and not last['logger_active']
state=read(OUT/'input_boundary_final.json');assert 'Start this demo?' in state['state'] and '"focus":null' in state['state'].replace(chr(92),'')
save('outcome.json',{'verdict':'FAIL','classification':'UNKNOWN','boundary':'generation2 START confirmation acquisition: simulated yaw5/pitch-5 focus null, pinch1/1 without activation','production_or_fixture_cause':'UNKNOWN_NOT_INVESTIGATED','generation1_both_decoded':True,'generation2_both_decoded':True,'streams':streams,'running_exit_batch_ms':read(OUT/'running_exit_batch.json')['elapsed_ms'],'accepted_commands':counts,'trials':1,'last_native_state':last,'third_entry':'NOT_EXECUTED','final_profile_loss':'NOT_EXECUTED','grant_remaining_s_at_boundary':read(OUT/'private_config_fingerprints.json')['expires_at']-1791758631.639,'no_retries':True,'full_Task7_pass':False})
save('final_comparison.json',{'source':source,'static_count':len(after['static_pins']),'static_pins_unchanged':True,'profile_before':before['profile'],'profile_after':after['profile'],'safe_settings_equal':before['profile']['settings']==after['profile']['settings'],'other_profile_drift':'UNKNOWN','native_pid':29520,'parent_pid':13444,'native_natural_exit':0,'parent_exit':0,'listeners_empty':True,'C_credentials_absent':True,'D_proof_absent':True,'persistent_TLS_untouched':True,'native_checks_passed':len(checks),'observer_quality':quality})
cpfile=H/'phase_checkpoint_offline_resume.json';cp=q.load_checkpoint(cpfile)
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,runtime='COMPLETED_WITH_INPUT_ACQUISITION_FAILURE',overall_Task7_pass=False,prior_offline_checkpoint={'path':str(cpfile.relative_to(ROOT)),'sha256':sha(cpfile)},remaining=['Generation2 confirmation focus/pinch boundary unresolved','Second natural COMPLETE trial and COMPLETE generation3 decoded re-entry NOT_EXECUTED','Final stopped native-profile loss/browser input cleanup NOT_EXECUTED','Final mandatory runtime confidence union incomplete'],source_checkpoint_sha256=o.CHECKPOINT_SHA)
for ident,status,names,scope in [
 ('T32-current-native-setup-cleanup','PASS_CURRENT',['native_checks.json','native_package_admission.json','exit.json','supervisor_cleanup.json','observer_quality.json'],'Package79/settings17/service/TLS and exact natural owned cleanup only'),
 ('T32-current-running-EXIT','PASS_CURRENT',['running_exit_batch.json','running_exit_settled.json','boundary_aborted_reconnected_before.json','journal_aborted_reconnected_before.ndjson','console_connect2.json'],'One confirmed START and accepted ABORT; fresh authoritative nonrunning before disposal; first immediate snapshot was still running and is not settlement proof'),
 ('T32-current-ABORTED-reentry-media','PASS_CURRENT',['generation1.jpg','generation2.jpg','console_generation2_decoded.json','boundary_aborted_reconnected_before.json','action_5_result.json'],'Second ordinary control/SDK generation Connected/stream_started and BOTH actual decoded native views; no autoSTART. Simulated desktop input, not physical Meta'),
 ('T32-current-gen2-confirmation-acquisition','FAIL',['trial2_confirm_focus.json','trial2_confirmation_view.jpg','input_boundary_final.json','console_input_boundary.json','native_current.json','phase_final.json'],'Visible modal, simulated5/-5 focus null and pinch1/1 no activation; production versus fixture cause UNKNOWN; no trial2')]:
 cp['checks'].append({'check_id':ident,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['current_reentry'],'dependencies':['current_source','current_profile','frozen_helper'],'valid':status=='PASS_CURRENT','invalidation_reason':None if status=='PASS_CURRENT' else 'Observed unresolved input acquisition','scope':scope,'evidence':{str((OUT/n).relative_to(ROOT)):sha(OUT/n) for n in names}})
q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
save('verdict.json',{'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'boundary':'post-reentry START confirmation focus/pinch did not activate','production_cause':'NOT_ESTABLISHED','running_EXIT':'PASS','ABORTED_second_generation_media':'PASS','trials':1,'Connect':2,'EnterXR':2,'cleanup':'PASS','native_exit':0,'parent_exit':0,'regular_cycle':17,'full_Task7_pass':False})
(OUT/'report.md').write_text(f'''# FAIL — post-reentry confirmation acquisition unresolved

The repaired ABORTED-state media boundary passed: two generation-specific Connected/stream_started=true receipts and actual BOTH decoded cockpit/highway views. The first trial's simulated-pinching running EXIT batch completed in3165.7605ms; durable PREPARE→START→oneABORT accepted. Later native aborted/timelinefalse/loggerfalse plus Demo stopped/input disposal establish settlement. The immediately issued running_exit snapshot still showed running and is explicitly not settlement proof. Ordinary keyboard catalog/Prepare selected approved unchanged inputs; initial catalog aim and one stale AX click did not activate and are not success claims.

Generation2 select/Prepare reached READY. The next START confirmation remained visible at simulated yaw5/pitch−5 with focus:null; one pinch press/release yielded1/1 without activation. Saved observations at22:43:51.639Z through22:44:15.312Z and screenshot document the exact boundary. This is UNKNOWN production versus fixture acquisition; no cause inferred from pixels. No second START, pose search, retry, source repair or crash investigation. Actual journal totals: PREPARE2, START1, ABORT1, RESET0; native trialcount1. Last native state armed/READY/time0/loggerfalse. Filename trial_002 reflects service IDs after selections, not two executed trials.

Current COMPLETE-state third generation, final stopped profile loss/input disposal and complete runtime confidence remain NOT_EXECUTED. Prior unrelated Meta/audio/warning/desktop/protocol/security/audit/confirmation proofs remain scoped historical; no full Task7 PASS. Proposed next step for owner review is a narrowly scoped input-ownership/focus-generation review using these saved observations, followed only by demonstrated repair and remaining checks; nothing dispatched/executed here.

Cleanup PASS: Kit29520 natural0,parent13444 exit0, {len(checks)} native checks,1089/1089 written samples/no failure/overflow. Full NDJSON retained despite ringtail overwrite. Media/view/gateway/claim released, XR inactive, stage closed, strict parent identity guard and all finalizers pass, owned listeners absent. Matching temporary C credentials and D proof removed; persistent TLS and owner processes preserved.

Source54/static93/helper25 and all4139 historical sealed entries exact; protected baseline/accepted artifacts remain unchanged. Profile8d342ff...→{after['profile']['raw_sha256']}, three safe settings equal, unrelated drift UNKNOWN. Eligible offline63JS/24composition/517Python/helper proofs reused without reruns. Same routed17, no new cycle or Git mutation.
''',encoding='utf-8')
save('sealed_hashes.json',{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),**{n:sha(OUT/n) for n in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint_final.json','final_comparison.json']}}))
