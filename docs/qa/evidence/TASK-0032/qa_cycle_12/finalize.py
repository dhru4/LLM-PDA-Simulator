"""Seal QA12 observer-quality failure without rewriting prior evidence."""
import sys,json,hashlib,copy
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;ROOT=o.ROOT;OUT=o.OUT;RUN=OUT/'browser_run'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assert all(o.sha(OUT/p)==h for p,h in read(OUT/'offline_sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
history={}
for name,r in read(OUT/'history_before.json').items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==r['seal_sha256'];seal=read(base/sn);assert all(o.sha(base/p)==h for p,h in seal.items());history[name]={'count':len(seal),'seal_sha256':r['seal_sha256'],'mismatches':[]}
assert sum(r['count'] for r in history.values())==1250;o.save('history_final.json',history)
for path,r in read(OUT/'prior_diagnostic_preservation.json').items():
    p=ROOT/path;assert o.sha(p)==r['sha256'];assert all(o.sha(ROOT/rel)==h for rel,h in read(p).items())
o.save('prior_diagnostic_preservation_final.json',read(OUT/'prior_diagnostic_preservation.json'))
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==r['sha256'] for p,r in read(probe/'stageb-evidence-seal.json')['files'].items())
checks=read(RUN/'native_checks.json');assert len(checks)==27 and [r['name'] for r in checks if not r['passed']]==['observer_evidence_quality']
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==1 and not clean['remaining_owned'] and not clean['relevant_listeners'] and not clean['actions']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert read(RUN/'gui_shape_before_scene.json')==read(RUN/'gui_shape_after_disable.json')
samples=[json.loads(line) for line in (RUN/'native_samples.ndjson').read_text().splitlines()]
quality=read(RUN/'observer_quality.json');assert len(samples)==quality['sample_count']==quality['written_samples'] and not quality['failed'] and not quality['sample_overflow']
assert all(r['runtime_state']=='empty' and r['event_sequence']==0 and r['trial_state']=='IDLE' and r['time_s']==0 and not r['events_fired'] and not r['logger_active'] for r in samples)
assert any(r['xr_display'] for r in samples)
profile=read(RUN/'control_profile.json');assert profile['restored'] and profile['evidence_quality']=='UNKNOWN' and profile['overhead_fraction']>.05
logs=(RUN/'console.log').read_text(errors='replace');assert 'Traceback' not in logs and 'AttributeError' not in logs
scan=[{'line':i+1,'text':line} for i,line in enumerate(logs.splitlines()) if '[Error]' in line or 'Exception' in line or 'shutdown' in line or 'auto-exposure' in line]
o.save('native_log_review.json',{'console_sha256':o.sha(RUN/'console.log'),'traceback_or_attribute_error':False,'matching_lines':scan,'natural_nonzero_exit_reason':'QA observer quality assertion; not a captured production exception'})
summary={k:v for k,v in profile.items() if k!='records'}
summary.update(complete_native_samples=len(samples),ndjson_sha256=o.sha(RUN/'native_samples.ndjson'),native_mutations=0,all_empty_idle_time0=True,scoped_timing_acceptance='FAIL: recorded aggregate overhead exceeds frozen five-percent bound',cost_interpretation='Profile callback finally measures every invoked callback including rejected events/identities; snapshot adds Observation owner_cost. Receipt does not split contributions or provide an uninstrumented counterfactual. No simulator latency regression inferred.',callback_source='browser_run/observation.py:47-85',owner_cost_source='browser_run/observation.py:96-111')
o.save('observer_quality_analysis.json',summary)
before=read(RUN/'dependency_before_launch.json');after=read(RUN/'dependency_after.json')
drift={p:{'before':h,'after':after['files'].get(p)} for p,h in before['files'].items() if after['files'].get(p)!=h}
o.save('runtime_final_comparison.json',{'drift':drift,'python_node_equal':before['python_node']==after['python_node'],'profile_exclusions':[],'future_reuse':'Requires exact harness dependency eligibility; no profile drift exclusion or old result relabeling'})
connect=read(RUN/'browser/connect_observed.json');media=read(RUN/'browser/media_observed.json')
control=[json.loads(r['message'].removeprefix('XRControl outcome ')) for r in connect['control_logs']]
assert [(r['phase'],r['event']) for r in control]==[('socket','open'),('hello','result'),('status','result'),('catalog','result')]
assert control[-1]['catalog_count']==2 and all(len(r['message'].encode())<=512 for r in connect['control_logs'])
assert any('"stream_started":true' in r['message'] and '"sdk_state":"Connected"' in r['message'] for r in media['xr_logs'])
outcomes=read(RUN/'media_outcomes_after_shutdown.json')['outcomes'];assert len(outcomes['attempts'])==2 and all(r['upstream_status']==101 and r['downstream_accepted'] and r['result']=='ok' for r in outcomes['attempts'])
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline_ready.json');assert not q.validate_checkpoint(cp)
meta={'runtime_before':before,'runtime_after':after,'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers':read(RUN/'helper_freeze.json'),'recipe':read(RUN/'recipe_frozen.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'native_admission':read(RUN/'native_admission.json'),'profile_quality':summary,'signaling_outcomes':outcomes,'complete_samples_sha256':o.sha(RUN/'native_samples.ndjson')}
paths=list(source['sha256'])+[str(p.relative_to(ROOT)).replace('\\','/') for p in RUN.glob('*.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':12,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
for cid,status,scope in [('T32-native_smoke','FAIL','Native startup and teardown subsets pass, but required observer quality fails and natural exit is1'),('T32-browser_connect','PASS_CURRENT','One actual verifiedTLS browser socket/hello/status/catalog2 succeeds; no full lifecycle or latency-quality claim'),('T32-native_media_admission','PASS_CURRENT','Zero-owned waiting -> approvedscene/sameeditorservice/nonfailed17owned/cloudxr-webrtc/PID49100')]:
    row=next(r for r in cp['checks'] if r['check_id']==cid);row.update(common,status=status,valid=status=='PASS_CURRENT',invalidation_reason=scope if status=='FAIL' else None,scope=scope)
for cid,status,scope in [('T32-browser_decoded_stereo_subset','PASS_CURRENT','Single IWER session: actual native cockpit/highway in both views and local panel, stream_started Connected, two admitted upstream101/downstreamaccepted media routes; no input/lifecycle/Meta claim'),('T32-control_timing_quality','FAIL','Aggregate overhead16.927876% exceeds approved5%; timing UNKNOWN, no causal simulator-performance claim'),('T32-native_teardown_subset','PASS_CURRENT','All10 cleanup assertions pass, no actual callback traceback, public ownership/runtime/gui restored and unsavedstageclosed; natural exit1 due observerquality prevents full smokePASS')]:
    cp['checks'].append(dict(common,check_id=cid,status=status,valid=status=='PASS_CURRENT',invalidation_reason=scope if status=='FAIL' else None,scope=scope))
cp.update(verdict='FAIL',classification='TEST_ERROR',first_failed_tier=3,overall_qa_complete=False,cumulative_cycle=12,automatic_retry=False)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':12,'verdict':'FAIL','classification':'TEST_ERROR','first_failed_tier':3,'first_failed_assertion':'observer_evidence_quality: measured overhead <=5%','observed_overhead_fraction':profile['overhead_fraction'],'timing_evidence_quality':'UNKNOWN','fresh_python':507,'fresh_javascript':49,'fresh_repository_commands':4,'pass_reused':0,'native_assertions_pass':26,'native_assertions_fail':1,'browser_connect':'PASS_CURRENT subset','actual_decoded_stereo':'PASS_CURRENT subset','browser_connect_attempts':1,'xr_entry_attempts':1,'mutations':0,'natural_exit':1,'forced_exit':False,'owned_cleanup_complete':True,'production_shutdown_exception_observed':False,'source51_unchanged':True,'prior1250_qa_preserved':True,'prior233_diagnostic_preserved':True,'portable_probe12_preserved':True,'offline27_seal_preserved':True,'remaining':'simulated head-look/pinch selection and all participant lifecycle, separate installed Meta, native regression/security/edge/confidence NOT_EXECUTED','recommended_plan':'Correct only QA observer measurement overhead under separate Root approval; preserve five-percent bound and observed product subsets, no production fix inferred','automatic_retry':False})
report=f'''# TASK-0032 cumulative QA12 — FAIL

**TEST_ERROR**, first required failure during Tier3: approved observer quality is UNKNOWN because recorded aggregate instrumentation overhead was {profile['instrumentation_ms']:.6f}ms / {profile['window_ms']:.6f}ms = {profile['overhead_fraction']*100:.6f}%, above the frozen 5% bound. Stop on discovery; no retry, source repair or further acceptance. This is not a proved simulator defect.

## Observed successful subsets

Independent READY105 and51-source exact; all five offline phases freshly passed:507 Python,49 JavaScript and all four repository commands. No reused phase. The27-file offline seal remains unchanged.

Native Kit29540/HTTPSparent20588 admission passed16 assertions: zero-owned/nonfailed waiting_root before scene, approved OPENED stage and same-context public2-frame barrier, sole editor service EMPTY/IDLE, v4, cloudxr-webrtc exact registry/readback,17-owned/nonfailed profile, typed empty GUI dictionary, actual0.0.0.0:49100 listener owned by Kit. It is not a loopback-only listener claim. Source scene unchanged.

Owner manually enrolled; actualredirect02:41:29UTC, then exact /participant/?dev=iwer. Arm receipt02:41:53.2987UTC; ordinary Connect02:42:03.241UTC, arm age9.942s (<25s). Public finite console: socket29ms, hello4ms, status110ms, catalog102ms/count2. Safe initial invalid_state/readyfalse/connectedtrue. UI Choose a demo and EnterXR enabled. These are client-local durations, not validated physical/synchronized latency.

One EnterXR02:42:25.863UTC; stream_started02:42:26.929 with Connected/session_createdtrue. media_observed.jpg at02:42:37 visibly shows the native cockpit, highway and local participant panel in BOTH stereo views. Parent finite outcomes record2 admitted media routes, upstream101/downstream accepted, closed ok. This proves this run's successful signaling/media boundary, not a causal explanation of old QA8. Source unchanged media routing; no old failure rewritten. IWER input is honestly labeled simulated; no Meta or physical headset claim.

## First failure and limits

The30s timing window ended before EnterXR. Its quality failure was discovered during subsequent evidence review, after the above actual media observation, and immediately stopped further input/lifecycle acceptance. Profiler restored; all4 target identities each2775 returns,11100 total; bounded512-tail ring overwritten by design. Enough observations and maxhandler2.5515ms pass, but aggregate overhead16.9279% fails. No absence-of-records fast-cadence claim.

observation.py callback finally measures costs even for filtered-out events/identities; snapshot adds bounded Observation owner_cost. Thus the stored total is the helper's aggregate, without a split attribution or uninstrumented counterfactual. Preserve the raw data as UNKNOWN for cadence claims. No threshold waiver. The complete native_samples.ndjson has{len(samples)} rows matching writer count, no overflow; the512-row JSONtail is not used as full history. All samples EMPTY/IDLE/time0/eventsequence0/events empty/logger inactive; journal header only. No selection/PREPARE/START/RESET/ABORT trial commands occurred. Developer diagnostics expansion was attempted once without exposing controls; no further attempt after quality failure.

## Cleanup

Ordinary pagehide ended browserXR. Stop receipt02:43:39.787UTC had605.659s grant remaining. Initial supervisor mistakenly wrote an inert filename stop, then wrote the exact stop.json within seconds; both preserved, no timeout or relaunch. Original bounded helper observed stop and joined writer/profile before teardown. All10 teardown checks pass: XRinactive/public barriers, owner/accessors released, runtime restored system and original GUI shape, workers/writer/subscription and claim released, stopped timeline and unsaved stage closed. Natural exit1 intentionally reflects failed observer quality; never reported exit0/full smokePASS. No forced kill, actual traceback or AttributeError in console. Existing frame-in-shutdown/auto-exposure warnings retained, not suppressed. HTTPSshutdown returned; exact owned processes/listeners absent, no owner processes touched, no cleanup kills. Exact hash-matched ephemeral control/interface/proof removed; D proof absent; persistent CA/cert/key/trust retained.

## Checkpoints, required gaps and proposal

Source51, prior QA1250, diagnostics233, portableprobe12, protected6777/preexisting1052/acceptedTask6raw1381, refs/index and offline27 exact. New checkpoint uses repository harness with full current source/helpers/config/runtime facts before/after; raw profile drift retained without exclusions. It preserves scoped Connect/catalog, native admission, decoded stereo and teardown PASS_CURRENT observations, while full smoke and timing quality are FAIL. These subsets do not imply overall acceptance and require future exact dependency eligibility.

Simulated head-look/pinch actual selection, PREPARE, STARTconfirmation/running/natural TOR/HMI/completion, deterministic RESET, EXIT/ABORT/reconnect/loss, separate actual installed Meta native validation, remaining native compatibility/regression/audit faults, security/edge and final confidence remain NOT_EXECUTED. Overall FAIL, no release claim.

Proposal only: redesign QA-only timing measurement to avoid a continuous all-Python-callback cost (for example independently reviewed public-update cadence sampling or a strictly bounded duty cycle), retaining required request correlation, complete samples and original5% quality bound. Do not infer or change working production behavior. Re-admission/reuse must be decided by Root; no automatic13, implementation, new runtime attempt or Git operation. All raw logs remain on disk.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA12 final — FAIL (2026-10-09)

Independent READY105/source51/priorQA1250 and diagnostic233 verified; fresh507Python,
49JS/fourcommands PASS, zero reuse. Native16admission assertions PASS17owned/nonfailed
cloudxr-webrtc/sameeditorservice/PID29540 actual49100listener. Single browserConnect
PASS socket29/hello4/status110/catalog102ms(count2); actual IWER Connected stream and
cockpit/highway BOTH views with localpanel recorded. Simulated input only; no Meta claim.

First Tier3 failure TEST_ERROR: observer aggregate5078.369ms/30000.036ms =16.927876%
overhead exceeds frozen5%; timing UNKNOWN despite enough observations/restoredprofiler.
Stop on discovery; no source repair/retry. Complete1035row NDJSON nooverflow, allEMPTY/
IDLE/time0/events0; journalheaderonly. No selection/trial/lifecycle acceptance.

All10 actual teardown checks PASS, no captured callback traceback/AttributeError; natural
Kitexit1 solely observerquality, never full smokePASS. Unsavedstageclosed/runtimeGUIrestored,
workerwriterclaimreleased, HTTPSstopped, noownedprocess/listener/kills, matchingephemeral
credentialsremoved, persistenttrustpreserved. Source51/prior1250/offline27/protectedhistory
exact. Remaining participant simulatedinput/lifecycle/separateMeta/native/security/edge/
confidence NOT_EXECUTED. New report/verdict/checkpoint preserve actual scopedPASS evidence
and fullFAIL. QA-only lower-overhead measurement proposal; no automatic13 or Git.

'''
assert '### Cumulative QA12 final' not in text and text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal);print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
