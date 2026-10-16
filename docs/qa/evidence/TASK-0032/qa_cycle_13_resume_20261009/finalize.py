"""Seal the first new QA13 UI/control boundary failure and passing subsets."""
import sys,json,hashlib,copy
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;RUN=OUT/'browser_run';sys.path.insert(0,str(RUN))
from prepare import ROOT,old as o,q,sha
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n')
OLD=OUT.parent/'qa_cycle_13'
assert sha(OLD/'operator_wait_sealed_hashes.json')=='f4c558b8d53f6df2f606b6aba4a7b455d9fe51a6e07d313105e6318afe50c1ff'
assert all(sha(OLD/p)==h for p,h in read(OLD/'operator_wait_sealed_hashes.json').items())
history=read(OLD/'history_final.json')
for name,r in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert sha(base/sn)==r['seal_sha256'] and all(sha(base/p)==h for p,h in read(base/sn).items())
assert sum(r['count'] for r in history.values())==1363
save('historical_preservation_final.json',{'prior1363_and_operator_wait88_exact':True,'history':history,'operator_wait_seal':sha(OLD/'operator_wait_sealed_hashes.json')})
for path,r in read(OLD/'prior_diagnostic_preservation_final.json').items():
    p=ROOT/path;assert sha(p)==r['sha256'] and all(sha(ROOT/rel)==h for rel,h in read(p).items())
probe=OUT.parent/'implementation/repair_06';assert sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(sha(probe/p)==r['sha256'] for p,r in read(probe/'stageb-evidence-seal.json')['files'].items())
source=o.snapshot();assert not source['mismatches'];save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
checks=read(RUN/'native_checks.json');assert len(checks)==27 and all(r['passed'] for r in checks)
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==0 and not clean['remaining_owned'] and not clean['relevant_listeners'] and not clean['actions']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert read(RUN/'gui_shape_before_scene.json')==read(RUN/'gui_shape_after_disable.json')
logs=(RUN/'console.log').read_text(errors='replace');assert 'Traceback' not in logs and 'AttributeError' not in logs
save('native_log_review.json',{'sha256':sha(RUN/'console.log'),'actual_traceback_or_attribute_error':False,'bounded_matches':[{'line':i+1,'text':line} for i,line in enumerate(logs.splitlines()) if '[Error]' in line or 'Exception' in line or 'shutdown' in line or 'auto-exposure' in line]})
samples=[json.loads(line) for line in (RUN/'native_samples.ndjson').read_text().splitlines()];quality=read(RUN/'observer_quality.json')
assert len(samples)==quality['sample_count']==quality['written_samples'] and not quality['sample_overflow'] and not quality['failed']
assert all(r['time_s']==0 and not r['events_fired'] and not r['automation_active'] and not r['logger_active'] for r in samples)
assert {r['runtime_state'] for r in samples}=={'empty','armed'} and max(r['event_sequence'] for r in samples)==1
profile=read(RUN/'control_profile.json');assert profile['evidence_quality']=='usable' and profile['restored'] and not profile['active'] and not profile['cleanup_failed'] and profile['global_events_zero'] and profile['foreign_unchanged'] and profile['code_identity_valid']
assert profile['overhead_fraction']<=.05 and profile['maximum_handler_ms']<=50 and profile['window_ms']>=30000
summary={k:v for k,v in profile.items() if k!='records'};summary['complete_native_samples']=len(samples);summary['no_trial_started']=True
save('monitoring_quality_summary.json',summary)
journal=[json.loads(s) for s in (RUN/'command_journal.ndjson').read_text().splitlines()];assert len(journal)==3
intent,outcome=journal[1:];assert intent['command']==outcome['command']=='PREPARE' and intent['phase']=='intent' and outcome['phase']=='outcome' and outcome['accepted'] is True and outcome['resulting_state']=='READY' and outcome['reason']=='none'
assert all(intent[k]==outcome[k] for k in ('journal_id','audit_sequence','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns'))
save('authoritative_prepare_summary.json',{'command':'PREPARE','matching_intent_outcome':True,'accepted':True,'resulting_state':'READY','reason':'none','server_receive_utc_ns':outcome['server_receive_utc_ns'],'no_START_RESET_ABORT_records':True,'journal_sha256':sha(RUN/'command_journal.ndjson')})
first=read(RUN/'browser/prepare_release.json');later=read(RUN/'browser/first_failure.json')
assert 'Connection lost. Demo may still be running.' in first['dom'] and 'heading "Ready"' in later['dom']
assert all(len(r['message'].encode())<=512 for r in later['control_logs']+later['xr_logs'])
outcomes=read(RUN/'media_outcomes_after_shutdown.json')['outcomes'];assert len(outcomes['attempts'])==2 and all(r['upstream_status']==101 and r['downstream_accepted'] and r['result']=='ok' for r in outcomes['attempts'])
before=read(RUN/'dependency_before_launch.json');after=read(RUN/'dependency_after.json');save('runtime_final_comparison.json',{'drift':{p:{'before':h,'after':after['files'].get(p)} for p,h in before['files'].items() if after['files'].get(p)!=h},'python_node_equal':before['python_node']==after['python_node'],'profile_exclusions':[]})
cp=q.load_checkpoint(OUT/'phase_checkpoint_admission.json')
meta={'runtime_before':before,'runtime_after':after,'helpers':read(RUN/'helper_freeze.json'),'recipe':read(OUT/'recipe_frozen.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'launch':read(RUN/'launch.json'),'monitoring_quality':summary,'complete_ndjson_sha256':sha(RUN/'native_samples.ndjson'),'signaling_outcomes':outcomes,'profile_exclusions':[]}
paths=list(source['sha256'])+[str(p.relative_to(ROOT)).replace('\\','/') for p in RUN.glob('*.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':13,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
scopes={'T32-native_smoke':'All27 observer/native/teardown checks PASS and actual naturalexit0, no shutdown traceback; not full feature regression','T32-browser_connect':'Initial verifiedTLS socket/hello/status/catalog2 successful; subsequent transient feedback captured separately','T32-native_media_admission':'Fresh zero-owned waiting/current approvedstage/sole editorservice/nonfailed17owned/WebRTC/PID49100','T32-browser_decoded_stereo_subset':'Native cockpit/highway BOTH views/localpanel and Connected, actual media upstream101/downstreamaccepted; IWER simulated only','T32-control_timing_quality':'Actual30.032s window spans Connect+active stream;1.67486percent measured helpercost/max1.1964ms, localmonitoring clean release/foreign state intact; VMdelivery overhead unmeasured','T32-native_teardown_subset':'Ten teardown checks plus no captured production exception, runtimeGUIrestored/unsavedstageclosed/resourcesclean/natural0'}
for cid,scope in scopes.items():
    row=next(r for r in cp['checks'] if r['check_id']==cid);row.update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None,scope=scope)
cp['checks'].append(dict(common,check_id='T32-simulated_head_pinch_selection',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Documented visible headkeyboard controls yield yaw5/pitch-5 focusselect:visual; separate pinchbutton Enter press/release frames cause selected visual and nativeevent1 ARMED/READY. No DOM catalog-button activation.'))
cp['checks'].append(dict(common,check_id='T32-browser_prepare_ui',status='FAIL',valid=False,invalidation_reason='Transient Connection lost during Prepare; later Ready with accepted authoritative PREPARE and no retry. Exact cause UNKNOWN.',scope='Actual pinch on prepare, command accepted; UI correctness not accepted.'))
cp.update(cycle=13,cumulative_cycle=13,state='COMPLETE_QA_CYCLE',verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,overall_qa_complete=False,same_cycle_resume=False,automatic_retry=False)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':sha(OUT/'phase_checkpoint_final.json')})
save('verdict.json',{'task':'TASK-0032','cycle':13,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'first_failed_assertion':'Prepare flow must not display unsubstantiated Connection lost feedback during successful operation','first_observed_utc':first['utc'],'later_ready_utc':later['utc'],'prepare_accepted':True,'prepare_receive_utc_ns':outcome['server_receive_utc_ns'],'actual_transport_loss_proved':False,'offline_pass_reused':5,'python_tests_reused':507,'javascript_tests_reused':49,'helper_tests_reused_same_cycle':14,'native_checks_passed':27,'monitoring_quality_pass':True,'head_pinch_selection_pass':True,'decoded_both_views_pass':True,'trial_started':False,'natural_exit':0,'owned_cleanup_complete':True,'source51_unchanged':True,'prior1363_and_partial88_preserved':True,'remaining_required':'START/completion/TOR-HMI/reset/EXIT-ABORT/reconnect, separate installedMeta, remainingnative/security/edge/confidence NOT_EXECUTED','recommended_plan':'Read-only correlate current renewal sequence/status callbacks with transient UI feedback; if proved, propose minimal control-feedback correction and deterministic test preserving real-loss warning/security/deadlines. No change or retry now.'})
report=f'''# TASK-0032 cumulative QA13 — FAIL

**UNKNOWN**, first Tier3 UI/control-boundary failure. At16:50:42.988UTC, immediately after simulated pinch release on Prepare, the page reported **Connection lost. Demo may still be running.** and disabled participant controls. Read-only observation at16:50:55.243 showed **Ready** and START enabled without another action. The durable PREPARE outcome is acceptedtrue/READY/none. Do not describe this as rejected PREPARE, actual network loss or failed simulator preparation. Stop on first new error; no START, retry or reconnect was initiated by QA.

## Completed independent checks and actual runtime

Same unfinished cycle13 resumed under Root admission in a new directory; prior88-file wait seal untouched. Independent frozen READY105/anchor/source51 verified. Existing harness fingerprints and actual runtime bytes permit five PASS_REUSED phases:507Python,49JS and four repository commands. The14 same-cycle helper tests reused with exact script and installedPython binary facts; no gratuitous rerun. Frozen v3 native/observation helpers are byte-identical. No production/source changes.

Native Kit7476/HTTPSparent34840 admitted after accepted launcher verification: approved OPENED scene/same public viewport frame barrier, sole editor service EMPTY/IDLE/no preseed, healthy17owned media profile, exact cloudxr-webrtc and actual0.0.0.0:49100 owned listener. Trusted HTTPS/WSS unchanged, no security bypass. Owner manually enrolled and Root deleted Dproof. Exact ?dev=iwer preceded single Connect.

Arm16:46:30.805480UTC, ordinaryConnect16:46:37.714 (age6.909s). Finite client diagnostics socket21ms/hello4/status104/catalog104,count2. EnterXR16:46:51.149; actualstream_started16:46:52.209 within the same measured window. media_observed.jpg shows decoded native cockpit/highway BOTH views with local participant panel. Two parent media routes admitted, actual upstream101/downstreamaccepted and eventual closedok. This proves this run, not the cause of old QA8.

Corrected local-monitor quality PASSES: window{profile['window_ms']:.6f}ms, measured callback+owner cost{profile['instrumentation_ms']:.6f}ms ({profile['overhead_fraction']*100:.6f}%), maxhandler{profile['maximum_handler_ms']:.6f}ms;2607 observations each of4 targets. Global eventszero/foreignunchanged/codeidentityvalid, activefalse/restoredtrue/cleanupfailedfalse. Whole-window counters preserved with512timingtail overwritten by design. VM event-delivery cost remains unmeasured; no total empirical slowdown claim. Quality checked before selection/lifecycle input.

## Actual simulated input and first failure

Developer diagnostics initially stayed collapsed after a mouse click; DOM showed11 button nodes, so ordinary keyboard Enter on its visible summary expanded it. Initial mouse head-control clicks did not visibly change values; documented ArrowLeft/ArrowUp/ArrowDown through managed browser controls did. No hiddenJS, runtime injection or direct service invocation. Pose changes and native image movement recorded. At yaw5/pitch-5 focusselect:visual, separate Pinch press/release buttons activated via keyboardEnter across many actual XRframes; counters1/1, visualdemo pressed and Prepare enabled. Native eventsequence0->1, EMPTY->armed/READY/time0. This is simulated head/hand evidence, not real eye/hand/Meta.

Further documented head input yaw10/pitch-10 focusedprepare. Pinchpress produced2/1, release2/2 and transient Connectionlost DOM at16:50:42.988. The prior safe control log already had a new socketopen11ms/hello2/status104 at16:50:34.504-34.613, reasonstale/connectedtrue; no terminalerror/close diagnostic. This new generation was not initiated by a QA Connect click. Source permits internal renewal at sequence240, but exact causal sequence and why feedback persisted need investigation; the current finite records do not prove transportloss.

Journal has header plus matching PREPARE intent/outcome, acceptedtrue resultingREADY reasonnone, server_receive_utc_ns1791564643094503300 (~16:50:43.0945033), shortly after the first DOM observation. No START/RESET/ABORT records. LaterReady recovered without retry. No SELECT lifecycle-audit record is claimed; its actual service transition and UI/pinch evidence are separate. Full NDJSON{len(samples)} rows matches writer count/nooverflow, states empty/armed, maxevent1, alltime0/eventsfiredempty/automationfalse/loggerinactive. Scientific trial never began.

## Cleanup and preservation

Ordinary pagehide disposed browserXR, then stop at16:51:27.223 with390.722s grantremaining. No continued acceptance. All27 native helper/quality/teardown assertions PASS, including10 cleanup checks. Actual native log contains no traceback/AttributeError; existing auto-exposure/frame-in-shutdown warnings retained. Native naturalexit0; publicowner/accessors/workers/writer/subscription/claim released, runtime restoredsystem/originalGUIshape, stoppedtimeline/publicbarrier/unsavedstageclose. HTTPSshutdown returned; no remainingownedprocess/listener, no kills or ownerprocesschanges. Exact launch-matched ephemeralconfigs/proof removed, Dproofabsent, persistentCA/cert/key/trust unchanged. Scene unchanged.

Source51, priorQA1363 pluspartial88, diagnostic233, portableprobe12, protected6777/preexisting1052/acceptedTask6raw1381 andrefs/index exact. Current fullsource/helper/config/runtime before-after facts retained with no profile exclusions. Checkpoint preserves five offlinePASS_REUSED and narrowly scoped native/control/media/monitoring/headpinchPASS_CURRENT, while PrepareUI FAIL blocks overall acceptance.

## Gaps and proposed investigation

STARTconfirmation/running/naturalTOR-HMI/completion, deterministicRESET, EXIT/ABORT/reconnect/loss, separateactualinstalledMeta native validation, remainingnativecompatibility/regression/auditfaults, security/edge and finalconfidence remain NOT_EXECUTED. No IWER-as-Meta or fullrelease claim.

Proposal only: correlate the existing renewal boundary, copied connection/status callbacks and app feedback/poll ownership against captured timestamps and accepted PREPARE. If a local planned renewal wrongly triggers persistent loss feedback, propose a minimal correction and deterministic regression that still preserves genuine-loss warnings, uncertain mutations, approvedcopy/security and originaltimeouts. Do not change working simulator/media or retry based on inference. Root owns classification/design/newauthorization. No automatic14, productionedit or Git. Raw logs/images/NDJSON remain on disk.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA13 resumed final — FAIL (2026-10-09)

Samecycle continuation preservespartial88/prior1363. READY105/source51 exact; fiveoffline
phasesPASS_REUSED(507Python/49JS/fourcommands),14samecyclehelpertests exactreused. Native
Kit7476/HTTPS34840 healthy17/WebRTC/PID49100/sameeditorservice. ActualConnect/catalog2,
decodedcockpit/highwayBOTHviews and publiclocalmonitoring30.032s PASS1.67486%/1.1964ms,
cleanrelease/foreignstatepreserved. Actualsimulatedheadfocus+pinch selectedvisual, nativeevent1.

FirstTier3 UNKNOWN: Preparepinchrelease UI Connectionlost16:50:42.988 then Ready16:50:55.243
withoutretry. DurablePREPARE acceptedtrue/READY, receive16:50:43.0945033; no provednetworkloss.
Finite earliernewgenerationhello/status stale/connectedtrue at16:50:34.5 retained forproposal.
NoSTART/trial/reconnectattempt. All27nativechecksPASS/naturalexit0/nocallbackexception,
resourcesstagecredentials cleaned/no kills; source/history exact. Allremaininglifecycle/
separateMeta/native/security/confidence NOT_EXECUTED. qa_cycle_13_resume_20261009 report,
verdict/checkpoint/seal retain scopedPASS plusoverallFAIL. Narrowrenewal/UIfeedbackinvestigation
proposal only; no automatic14/sourcefix/Git.

'''
assert '### Cumulative QA13 resumed final' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
save('sealed_hashes.json',seal);print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,sha(OUT/name))
