"""Detached review/closeout only. Never imports or launches native runtime."""
import difflib,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('D:/ov/LLM-PDA-Simulator')
RUN=HERE/'runs/20261004T055830377193Z-51ef5ff7406c453d82e278f707745efd'
OUT=HERE.parent/'final_extra3_handoff';OUT.mkdir(exist_ok=False)
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
s=read(RUN/'native_evidence.json');w=read(RUN/'wrapper.json')
before=read(RUN/'raw_source_001_01_ego_automation_test_fixed_visual_only_prepared.json')
after=read(RUN/'canonical_source_before_service_shutdown.json')
shutdown=read(RUN/'canonical_source_after_service_shutdown.json')
diff=[]
for path in before['texts']:
    assert path in after['texts']
    diff.extend(difflib.unified_diff(before['texts'][path].splitlines(True),after['texts'][path].splitlines(True),fromfile='prepared/'+path,tofile='post_ABORT/'+path))
(OUT/'prepared_to_post_abort_source.diff').write_text(''.join(diff),encoding='utf-8')
removed=[line.rstrip() for line in diff if line.startswith('-') and 'exposure:iso' in line]
added=[line.rstrip() for line in diff if line.startswith('+') and 'exposure:iso' in line]
assert removed and added and any('= 100' in line for line in removed) and any('= 100' not in line for line in added),(removed,added)
assert before['facts']['iso']['layer_specs'][0]['has_default'] is True
assert after['facts']['iso']['layer_specs'][0]['has_default'] is False
assert shutdown['facts']['iso']==after['facts']['iso']
failed=[v for v in s['checks'] if not v['passed']]
assert len(failed)==1 and failed[0]['name']=='bounded_world_ISO_camera_edit_identity'
absence=[row for row in w['owned_shutdown_samples'] if not row['remaining_owned'] and not row['owned_endpoints'] and not row['ambiguous_endpoints'] and row['quit_elapsed_seconds']<=30]
assert absence and w['has_exited'] is True and w['process_exit_code']==1 and w['forced_termination'] is False
log=(RUN/'kit_run.log').read_text(encoding='utf-8',errors='replace')
errors=[line for line in log.splitlines() if '[Error]' in line or '[Fatal]' in line or 'Traceback (most recent call last)' in line]
facts={'verdict':'FAIL','classification_recommendation':'REGRESSION_ERROR','cause':'UNKNOWN; authored ISO deletion established, exact writer and cross-version causality not established',
 'tier':'Tier3 applicable migration baseline','first_failure':failed[0],
 'before':before['facts']['iso'],'post_ABORT':after['facts']['iso'],'post_service_shutdown':shutdown['facts']['iso'],
 'raw_ISO_lines':{'removed':removed,'added':added},'source_diff_sha256':sha(OUT/'prepared_to_post_abort_source.diff'),
 'raw_sources':{str(path):sha(path) for path in (RUN/'raw_source_001_01_ego_automation_test_fixed_visual_only_prepared.json',RUN/'canonical_source_before_service_shutdown.json',RUN/'canonical_source_after_service_shutdown.json')},
 'native_runtime':s['runtime_identity'],'startup_source_routing_true':next(v for v in s['checks'] if v['name']=='desktop_original_source_routing_true'),
 'cleanup':[{'name':row['name'],'passed':row['passed']} for row in s['cleanup']],
 'logger_finalized_abort':s['cleanup'][0]['observed']['logger'],
 'QA_release':read(RUN/'qa_release_receipt.json'),'native_log_errors':errors,
 'wrapper':{k:w.get(k) for k in ('kit_pid','process_exit_code','has_exited','termination_kind','forced_termination','all_owned_absent_within_30s','shutdown_timeout','remaining_owned','owner_meta_preserved','shared_profile_rows_match')},
 'independent_owned_absence':{'first_seconds':absence[0]['quit_elapsed_seconds'],'actual_poll':absence[0]['actual_poll'],'owned_birth_count':len(w['process_history']),'endpoints':absence[0]['owned_endpoints'],'interpretation':'Natural assertion exit1; exact owned birth identities/endpoints absent within30s. Raw combined zero-exit gate remains FAIL; no production process linger inferred.'},
 'cases_completed':[],'saved_cases':'First exact case partially observed to1.60963s then ordinary ABORT. All12 admitted complete-case criteria NOT_EXECUTED after first failure.',
 'reuse':{'affected_offline':'../tier1_moving_anchor_summary.json PASS30+validators/Root161; unchanged source admission',
 'carry_reconnect':'../moving_ego_acceptance_4/qa_report.md scoped PASS, actual images/PhysX/fixed-head/ego anchor/19restore/3callback/no duplicate evidence',
 'desktop_after':'../desktop_after_moving_anchor_1/qa_report.md scoped PASS24, normal play/stop/reopen/source/ISO/natural0',
 'prior_manual':'Earlier owner-visible head rotation + scale-corrected translation PASS scoped; no repeated input'},
 'readiness_anchor_expected':'b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8',
 'cycle':'SAME owner additional3; original3/3+extra1FAIL+extra2FAIL preserved; no new cycle or repair',
 'signed_by':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),
 'route':'Orchestrator HUMAN_REVIEW_REQUIRED; protected authored-source baseline failure. No further native run/repair/commit.'}
(OUT/'qa_verdict.json').write_text(json.dumps(facts,indent=2),encoding='utf-8')
report=f'''# Independent Task3 additional-cycle3 verdict: FAIL

Tier3 migration baseline, first saved case `ego_automation_test / fixed_visual_only`, run `{RUN.name}` / Kit6532. **REGRESSION_ERROR**, exact cause UNKNOWN. The prepared DriverCamera authored `exposure:iso=100` becomes an attribute without a default during ordinary desktop play (first observed trial1.60963s). Composed ISO100, local camera matrix and source disk bytes remain unchanged. Full retained post-ABORT and post-service-shutdown USD corroborate the authored-default deletion; this is not a QA reader equivalence or vehicle-transform comparison fault. Exact writer and Kit-version causality remain unproven.

The desktop uses its approved default `saveUsdAttributes=True`; neither XR adapter was enabled and QA issued only existing public simulator lifecycle controls, with no USD/settings/pose writes. [Exact raw source diff](prepared_to_post_abort_source.diff) and [signed typed evidence](qa_verdict.json) retain all source opinions, including normal motion changes, without accepting them through key matching.

Ordinary ABORT finalized the unique developer logs. All5 independent cleanup checks pass: service/logger shutdown, named callback release, disk closure and stage close. QA subscriptions2→0. Natural exit1 is the failed assertion outcome; all owned birth identities and endpoints disappeared at {absence[0]['quit_elapsed_seconds']:.3f}s after quit. Raw combined exit0/shutdown gate remains failed, with no forced termination or inferred process leak. OwnerMeta27884 and approved shared profiles were preserved. No native Error/Fatal/actual traceback entries were found.

Current candidate-only carry/reconnect scoped PASS and current desktop-after24-check scoped PASS remain valid separate evidence. Current affected30 tests/validators/Root161 and unaffected prior automated evidence are reused with their pins. No completed saved migration case is claimed: all12 complete-case criteria remain NOT_EXECUTED after this failure. Consequently overall Task3 is FAIL and not researcher-ready.

Prior history is immutable. This closes the same additional3 cycle; no new cycle, source repair, launch or commit is authorized. Route to Orchestrator HUMAN_REVIEW_REQUIRED at the protected-source boundary. Signed Independent Omniverse QA Agent /root/qa, {facts['signed_utc']}.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
print(json.dumps({'verdict':'FAIL','classification':'REGRESSION_ERROR','raw_removed':removed,'raw_added':added,'absence_seconds':absence[0]['quit_elapsed_seconds'],'report':str(OUT/'qa_report.md')}))
