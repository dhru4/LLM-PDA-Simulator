from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
import run_tier1
HERE=Path(__file__).resolve().parent
ROOT=run_tier1.ROOT
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj): (HERE/name).write_text(json.dumps(obj,indent=2),encoding='utf-8')
run_tier1.scope('scope_final.json')
old=json.loads((HERE/'prior_qa_immutable_before.json').read_text())
oldrows=[{**r,'actual_sha256':sha(ROOT/r['path'])} for r in old]
assert all(r['sha256']==r['actual_sha256'] for r in oldrows)
write('prior_qa_immutable_after.json',{'count':len(oldrows),'mismatches':[],'rows':oldrows})
correction=json.loads((HERE/'collector_correction_test_error.json').read_text())
assert all(sha(HERE/path)==digest for path,digest in correction['attempt_hashes'].items())
run=json.loads((HERE/'current_native_run.json').read_text());out=Path(run['out'])
e=json.loads((out/'native_evidence.json').read_text())
w=json.loads((out/'wrapper.json').read_text())
cleanup=json.loads((out/'delayed_cleanup.json').read_text(encoding='utf-8-sig'))
assert not cleanup['remaining_owned'] and not cleanup['owned_endpoints'] and w['has_exited']
failed=[r for r in e['checks'] if not r['passed']]
assert failed[0]['name']=='source_immutable_active_0'
source=json.loads((out/'source_failure.json').read_text())
before=source['before'];active=failed[0]['observed']
first={'tier':2,'assertion':failed[0]['name'],'classification':'API_ASSUMPTION_ERROR','utc_recorded':failed[0]['utc'],
       'message':'Paused loaded source DriverCamera exposure:iso authored value 100 was cleared after system/OpenXR activation.',
       'before':before,'first_active':active,'after_disable':source['current'],
       'attribute_path':'/World/WizardVehicle1/Vehicle/DriverCamera.exposure:iso',
       'exact_diff_file':str(out/'source_failure.diff'),'writer_identity':'UNRESOLVED; renderer/XR activation correlated, exact supported control/writer requires Research. No QA USD writes.'}
write('first_failure_excerpt.json',first)
verdict={'task_id':'TASK-0028','qa_cycle':1,'repair_design':'repair1 r2','verdict':'FAIL',
         'signed_role':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),
         'classification':'API_ASSUMPTION_ERROR','first_failure':first,'tier1':'PASS','tier2':'FAIL','tier3':'NOT_EXECUTED','tier4':'NOT_EXECUTED',
         'run_id':run['run_id'],'kit_pid':w['kit_pid'],'raw_log':str(out/'kit_run.log'),'raw_log_sha256':sha(out/'kit_run.log'),
         'native_safety_readbacks':'PASS exactFalse before enable','nineteen_unique_actual_targets':'PASS',
         'nineteen_post_set_receipts':'PASS actual raw types/values match public ownership at each set return',
         'post_enable_gui_delta':e['post_enable_native_setting_changes'],
         'settings_restored_count':'NOT_CAPTURED','native_inactive_before_restore':'NOT_CAPTURED','candidate_callbacks_released':'NOT_CAPTURED',
         'cleanup_collection_gap':'The cleanup source assertion raised before later restoration/release checks; no evidence substitution or relaunch.',
         'qa_callbacks':e.get('qa_release'),'natural_exit':w['termination_kind'],'kit_exit_code':w['process_exit_code'],
         'forced_cleanup':False,'observed_owned_identities':cleanup['examined_count'],'remaining_owned':[],'owned_endpoints':[],
         'owner_meta_preserved':w['owner_meta_preserved'],'active_runtime':cleanup['active_runtime'],'previous_active_runtime':cleanup['previous_active_runtime'],
         'source_disk':'PASS exact frozen/protected source bytes; loaded authoring FAIL distinct from disk',
         'protected_rows':1273,'candidate_rows':6,'earlier_qa_immutable_rows':len(oldrows),'first_attempt_immutable_files':len(correction['attempt_hashes']),
         'captures_requested':len(e['capture_requests']),'metavr_live_queries':'NOT_EXECUTED','both_eye_scene':'NOT_EXECUTED','compositor_delivery':'NOT_EXECUTED',
         'head_motion_ego_isolation':'NOT_EXECUTED','actual_physx_driver_carry':'NOT_EXECUTED','desktop_after':'NOT_EXECUTED strict tier stop','repeat_sessions_tracking_edges':'NOT_EXECUTED',
         'raw_error_line_count':sum('[Error]' in line for line in (out/'kit_run.log').read_text(errors='replace').splitlines()),
         'new_exceptions_or_waivers':False,'project_repair_count_consumed_by_qa':0,
         'own_tooling_errors':'First attempt ownership timing assumption and WinError5 preserved as TEST_ERROR, not project defects.',
         'route_recommendation':'Research: exact supported public prevention of camera exposure source authoring; no camera rewrite, vendor patch, waiver or QA gate weakening. Then reviewed bounded Implementation and fresh PreQA.'}
write('qa_verdict.json',verdict)
report=f'''# Independent Task3 repair1 r2 QA — FAIL

Signed: Independent Omniverse QA Agent `/root/qa`, {verdict['signed_utc']}. First actual failing tier: **Tier2, `source_immutable_active_0`, API_ASSUMPTION_ERROR**. Run `{run['run_id']}`, Kit PID {w['kit_pid']}.

The first active source snapshot changed DriverCamera's authored `float exposure:iso = 100` to `float exposure:iso` with no value. The scientific timeline remained paused, root/edit target and authored ego/camera transforms matched. Loaded source serialization changed from `2ca7aae65e103ce7dd6f5fc0a5835e6c4ae099c1c34e7e94351e7070addaa573` to `0d3fa1388e08fdd76521bc260e7cd75a725d827b757f9001d05ba395c1902b1d`; the residue persisted immediately after disable request. `first_failure_excerpt.json` retains the first active observation, and the run's `source_failure.json`/`source_failure.diff` retain exact layer text and diff. No QA source authoring occurred. The exact vendor writer/public prevention mechanism remains unresolved; correlation with XR activation does not identify a writer.

Tier1 independently passed all required validators, full366 units, deterministic builds and old/new dry runs. Fresh independently pinned anchor gate passed105/105. Runtime startup persistence was False/bool; all nineteen independent native transient targets were valid/unique; runtime/system display and three source-prevention flags passed native safety readbacks. All nineteen synchronous post-set actual stored values/types matched public candidate ownership. Native enable subsequently restored GUI layers to the original controllers/tooltips list; that delta is retained, not falsely treated as an ownership defect. Native log identifies Meta XR Simulator207.0.0, API1.1.53, system/OpenXR session creation and ready/beginning-session. These are not visible-color proof.

The prior collector-only attempt is immutable and classified TEST_ERROR: post-enable equality used the wrong ownership observation instant; evidence replacement encountered WinError5. Exact correction and11-file hashes are in `collector_correction_test_error.json`; bounded19-return read-only observation and finite evidence-only replacement retries changed no candidate/control/gate. The corrected run's source failure is separate. Retry-attempt timing was not separately instrumented; no WinError5 was observed in its retained log. No additional native run follows this verdict.

Cleanup is deliberately narrow: ordinary stop was requested, but the repeated source assertion short-circuited later collector checks. Actual nineteen-setting restoration, native inactivity-before-restoration, candidate3→0 release, final in-memory source closure and explicit stage-close results are **NOT_CAPTURED**; they are not asserted PASS. QA observers released2→0; public quit led to natural Kit code1, preserving failure rather than claiming zero-exit success. Delayed exact-birth/executable verification proves all31 owned identities and their endpoints absent without forced cleanup; owner Meta3308 and registry ActiveRuntime remain unchanged. The first collector attempt's30 identities are separately absent.

All1,273 protected rows, six reviewed r2 candidate hashes,68 earlier QA0/investigation files and first collector attempt hashes match. Branch/HEAD/Task2 ref remain unchanged. Source disk bytes are preserved; that does not waive loaded source authoring. Raw Kit log SHA256 `{verdict['raw_log_sha256']}`, Error lines {verdict['raw_error_line_count']} (both QA source assertions); no new exceptions, suppressions or waivers were applied.

Both-eye captures, Meta runtime/layer queries/recording, visible stereo scene, manual head isolation, genuine PhysX driver carry, desktop-after and Tier4 are NOT_EXECUTED under strict tier stop. Root should route Research to a supported public source-prevention design; no USD/camera rewrite, vendor patch or narrowed source invariant. Current counted repair1/3 remains root-owned; QA's tooling corrections consume no project repair.
'''
(HERE/'qa_report.md').write_text(report,encoding='utf-8')
print(json.dumps({'verdict':'FAIL','first_failure':first['assertion'],'classification':verdict['classification'],'owned_remaining':0,'tier1':'PASS','report':str(HERE/'qa_report.md')}))
