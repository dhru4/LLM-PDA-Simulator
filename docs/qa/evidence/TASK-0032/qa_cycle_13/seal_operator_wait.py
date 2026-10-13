"""Checkpoint an unfinished manual-enrollment wait; no overall QA verdict."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
ROOT=o.ROOT;OUT=o.OUT;RUN=OUT/'browser_run';q=o.q
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assert all(o.sha(OUT/p)==h for p,h in read(OUT/'offline_sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
history=read(OUT/'history_before.json')
for name,r in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==r['seal_sha256'];assert all(o.sha(base/p)==h for p,h in read(base/sn).items())
assert sum(r['count'] for r in history.values())==1363;o.save('history_final.json',history)
for path,r in read(OUT/'prior_diagnostic_preservation.json').items():
    p=ROOT/path;assert o.sha(p)==r['sha256'] and all(o.sha(ROOT/rel)==h for rel,h in read(p).items())
o.save('prior_diagnostic_preservation_final.json',read(OUT/'prior_diagnostic_preservation.json'))
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==r['sha256'] for p,r in read(probe/'stageb-evidence-seal.json')['files'].items())
checks=read(RUN/'native_checks.json');assert len(checks)==27 and [r['name'] for r in checks if not r['passed']]==['observer_evidence_quality']
profile=read(RUN/'control_profile.json');assert not profile['armed'] and not profile['active']
assert not (RUN/'control-profile-arm.json').exists()
samples=[json.loads(line) for line in (RUN/'native_samples.ndjson').read_text().splitlines()]
quality=read(RUN/'observer_quality.json');assert len(samples)==quality['sample_count']==quality['written_samples'] and not quality['failed'] and not quality['sample_overflow']
assert all(r['runtime_state']=='empty' and r['trial_state']=='IDLE' and r['event_sequence']==0 and r['time_s']==0 and not r['xr_display'] for r in samples)
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
outcomes=read(RUN/'media_outcomes_after_shutdown.json')['outcomes'];assert not outcomes['attempts'] and not any(outcomes['counters'].values())
clean=read(RUN/'final_owned_cleanup.json');ex=read(RUN/'exit.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==1 and not clean['remaining_owned'] and not clean['relevant_listeners'] and not clean['actions']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert read(RUN/'gui_shape_before_scene.json')==read(RUN/'gui_shape_after_disable.json')
logs=(RUN/'console.log').read_text(errors='replace');assert 'Traceback' not in logs and 'AttributeError' not in logs
o.save('partial_runtime_summary.json',{'native_admission_pass':True,'native_assertions_passed':26,'unarmed_quality_check_false':True,'quality_executed':False,'complete_ndjson_rows':len(samples),'all_empty_idle_time0_event0_no_display':True,'browser_enrollment_completed':False,'browser_connect_attempts':0,'xr_attempts':0,'signaling_attempts':0,'native_natural_exit':1,'exit_reason':'Unarmed observer quality is incomplete due pending manual enrollment, not a measured failure','teardown_checks_passed':10,'actual_shutdown_traceback':False,'owned_cleanup_complete':True,'scene_unchanged':True})
before=read(RUN/'dependency_before_launch.json');after=read(RUN/'dependency_after.json')
o.save('runtime_final_comparison.json',{'drift':{p:{'before':h,'after':after['files'].get(p)} for p,h in before['files'].items() if after['files'].get(p)!=h},'python_node_equal':before['python_node']==after['python_node'],'profile_exclusions':[]})
cp=q.load_checkpoint(OUT/'phase_checkpoint_admission.json')
meta={'runtime_before':before,'runtime_after':after,'helpers':read(RUN/'helper_freeze.json'),'recipe':read(RUN/'recipe_frozen.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'launch':read(RUN/'launch.json'),'complete_ndjson_sha256':o.sha(RUN/'native_samples.ndjson'),'profile_exclusions':[]}
paths=list(source['sha256'])+[str(p.relative_to(ROOT)).replace('\\','/') for p in RUN.glob('*.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':13,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
for cid,scope in [('T32-native_media_admission','Fresh waiting-zero-owned -> same editor/OPENEDstage/17owned healthy/WebRTC/PID49100; not full smoke or media'),('T32-native_teardown_subset','Ten teardown checks, originalruntimeGUIrestored/unsavedstageclose/resourcesreleased; natural exit1 due unarmed required observer prevents full smokePASS')]:
    row=next(r for r in cp['checks'] if r['check_id']==cid);row.update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None,scope=scope)
cp.update(cycle=13,cumulative_cycle=13,verdict=None,overall_qa_complete=False,state='OPERATOR_WAIT_INCOMPLETE',same_cycle_resume=True,automatic_renewal=False,resume_boundary='Fresh owned finite lease/manual enrollment -> exact dev route -> arm<25s -> one Connect/active stereo30s quality before all remaining interaction/lifecycle/Meta/security/confidence')
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_operator_wait.json',cp)
o.save('operator_wait_checkpoint.json',{'cycle':13,'state':'OPERATOR_WAIT_INCOMPLETE','overall_verdict_issued':False,'new_product_failure':False,'offline_pass_reused':5,'fresh_helper_tests':14,'native_admission_pass':True,'monitoring_quality_not_executed':True,'manual_enrollment_not_completed':True,'next':'Only on Root same-cycle admission and owner availability: independent exact reuse/provenance, fresh bounded config/owned endpoint/manual enrollment; no auto refresh','owned_cleanup':clean,'credentials_removed':cred['removed'],'checkpoint_sha256':o.sha(OUT/'phase_checkpoint_operator_wait.json')})
(OUT/'operator_wait_report.md').write_text(f'''# QA13 operator wait checkpoint

QA13 is unfinished; no overall PASS/FAIL verdict and no newly observed product defect. Root directed bounded cleanup after no owner Done/redirect. The last safe URL observation03:30:34UTC remained /participant/enroll. No authentication values were read, no Connect/EnterXR/selection/trial request or timing arm occurred.

Independent READY105/source51/history1363 and diagnostic233 exact. Five offline phases explicitly PASS_REUSED through unchanged harness fingerprints/runtime dependencies (507Python/49JS/fourcommands);14 new helper tests PASS in pinned KitPython3.12.13. Approved v3 helper/recipe pins and full before/after dependencies retained; no profile exclusions.

Kit29608/HTTPS9092 admission passed: sole editor service EMPTY/IDLE, approvedstage/currentviewport2framebarrier, healthy17owned cloudxr-webrtc and real0.0.0.0:49100 PID-owned listener. CompleteNDJSON{len(samples)} rows match writer count/nooverflow; all EMPTY/IDLE/time0/event0/no display. Journalheaderonly, signalingzeroattempts.

Controlled stop before780s; all10 teardown checks pass, originalruntime/system andGUI shape restored, publicowner/workers/writer/subscription/claim released, stopped timeline/unsavedstageclosed. Naturalexit1 reflects unarmed observer quality, not a measured overhead failure. No actual traceback/AttributeError. HTTPS returnedshutdown; noownedprocess/listener/kills. Dproof deleted only after matching current Cproofhash; matching external control/interface/proof removed, persistentCA/cert/key/trust preserved. SourceUSD/51 and allprotectedhistory exact.

Resume SAME cycle13 only after Root admission/owner readiness in a NEW unique directory; preserve this seal. Recheck exact fingerprints rather than repeat eligible offline work. Fresh finite lease and native endpoint/readiness are required; Root handles approved manual proof delivery. Then exact ?dev=iwer before Connect, armreceiptfresh<25s, single Connect and actual active decoded stereo within30s window; quality<=5%/50ms and clean monitoring required before simulatedheadlook/pinch/lifecycle acceptance. SeparateactualMeta and allremainingnative/security/confidence remain required. No automatic grant renewal/newcycle/source/Git actions.
''',encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA13 operator-wait partial checkpoint (2026-10-09)

IndependentREADY105/source51/prior1363 verified; five offline phases exactPASS_REUSED,
14fresh pinnedPython helpertestsPASS. FreshKit29608/HTTPS9092 nativeadmissionPASS17owned/
healthy/WebRTC/PID49100/sameeditorservice. Ownerenrollment stillpending at03:30:34UTC;
noarm/Connect/XR/trialattempt. Root instructed boundedcleanup, no automaticrenewal.
Naturalexit1 solelyunarmed observerquality incomplete, not anewproductfailure; tenactual
teardownchecksPASS/noactualtraceback/resourcesandephemeralcredentialsremoved/nokills.
New qa_cycle_13 operator_wait checkpoint preserves complete samples, source/history and
eligibleoffline/subset evidence. Samecycle13 remainsunfinished; no overallQAverdict or
automatic14. Freshownercoordinatedlease required on lateradmission; allremaininggatesheld.

'''
assert '### Cumulative QA13 operator-wait partial' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='operator_wait_sealed_hashes.json'}
o.save('operator_wait_sealed_hashes.json',seal)
print('sealed files',len(seal))
for name in ('operator_wait_report.md','operator_wait_checkpoint.json','phase_checkpoint_operator_wait.json','operator_wait_sealed_hashes.json'):print(name,o.sha(OUT/name))
