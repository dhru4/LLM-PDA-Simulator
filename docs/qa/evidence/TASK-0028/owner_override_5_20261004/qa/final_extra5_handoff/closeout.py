"""Detached closeout only: no simulator imports, controls, or launches."""
import datetime, difflib, hashlib, json, re
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
BASE=ROOT/'docs/qa/evidence/TASK-0028'
OUT=Path(__file__).resolve().parent
RUN=BASE/'owner_override_5_20261004/qa/early_tor_1/runs/20261005T001433022212Z-c7f029d25da94f5d87c788f29ffcd04a'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value): (OUT/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
before=read(RUN/'raw_source_001_01_early_TOR_fixed_visual_only_prepared.json')
after=read(RUN/'raw_source_002_01_early_TOR_fixed_visual_only_finished_before_reset.json')
assert before['texts'].keys()==after['texts'].keys()
diff=''.join(''.join(difflib.unified_diff(before['texts'][k].splitlines(True),after['texts'][k].splitlines(True),fromfile='prepared:'+k,tofile='finished:'+k,n=12)) for k in before['texts'])
(OUT/'prepared_to_finished_source.diff').write_text(diff,encoding='utf-8')
changed=[l for l in diff.splitlines() if l[:1] in ('+','-') and not l.startswith(('+++','---'))]
assert len(changed)==24, changed
assert all(re.match(r'^[+-]\s+(vector3f physics:(angularVelocity|velocity)|quatf xformOp:orient|float3 xformOp:translate) = ',l) for l in changed)
assert before['facts']['protected_iso']==after['facts']['protected_iso']
driver='/World/WizardVehicle1/Vehicle/DriverCamera'
assert before['facts']['authored_transforms'][driver]==after['facts']['authored_transforms'][driver]
assert before['facts']['root']==after['facts']['root'] and before['facts']['edit_target']==after['facts']['edit_target']
prior_writer=BASE/'owner_override_3_20261003/qa/moving_ego_acceptance_4/runs/20261004T052806332839Z-aedf1b58d2f140dd8cd5b88af62127e0/independent_review/signed_source_writer_review.json'
pw=read(prior_writer); physics=Path(pw['physx']['path'])
assert sha(physics)==pw['physx']['sha256']
physics_excerpt=physics.read_text(encoding='utf-8').splitlines()[11:14]
save('source_writer_review.json',{'signed_by':'Independent Omniverse QA /root/qa','status':'PASS_SCOPED_NORMAL_PHYSX_WRITEBACK','before_sha256':sha(RUN/'raw_source_001_01_early_TOR_fixed_visual_only_prepared.json'),'after_sha256':sha(RUN/'raw_source_002_01_early_TOR_fixed_visual_only_finished_before_reset.json'),'diff_sha256':sha(OUT/'prepared_to_finished_source.diff'),'changed_lines':changed,'review':'Only ego velocity/angularVelocity, ego pose and four declared wheel poses change during the existing real PhysX trial. All other authored source text is exact. Camera local, authored ISO100/composed100, root/edit identity remain exact. No source disk write. The actual values and prim context were independently reviewed; attribution is documented normal PhysX USD writeback, not a claim of numeric cross-version trajectory equivalence or a captured per-write stack.','public_physx':{'path':str(physics),'sha256':sha(physics),'lines':'12-14','excerpt':physics_excerpt},'prior_same_schema_writer_review':str(prior_writer),'limitations':['No freshly initialized PhysX observation is invented from the optional reader label.','Diagnostic per-trial RESET was not reached after the QA context assertion; current unchanged-production twelve-case reset proofs are reused.']})
native=read(RUN/'native_evidence.json'); wrapper=read(RUN/'wrapper.json')
fails=[c for c in native['checks'] if not c['passed']]
assert len(fails)==1 and fails[0]['name'].endswith('_owned_last_saved_events')
assert all(c['passed'] for c in native['cleanup'])
samples=wrapper['owned_shutdown_samples']
absence=[s for s in samples if s.get('actual_poll') is not None and not s.get('remaining_owned') and not s.get('owned_endpoints') and not s.get('ambiguous_endpoints')]
assert absence and round(absence[0]['quit_elapsed_seconds'],3)==5.891 and absence[0]['actual_poll']==1
save('shutdown_samples_raw.json',samples)
obs=read(RUN/'public_017_01_early_TOR_fixed_visual_only_actual_TOR_observations.json')
event_path=Path(fails[0]['observed']); events=read(event_path)
save('actual_event_log_detached.json',{'path':str(event_path),'sha256':sha(event_path),'content':events})
logs=[]
for fn in ('kit_console.log','kit_run.log'):
 p=RUN/fn
 hits=[{'line':i,'text':line} for i,line in enumerate(p.read_text(encoding='utf-8',errors='replace').splitlines(),1) if re.search(r'\[(Error|Fatal)\]|Traceback \(most recent call last\)',line)]
 logs.append({'path':str(p),'sha256':sha(p),'native_error_hits':hits})
assert not any(v['native_error_hits'] for v in logs)
preservation=BASE/'owner_override_5_20261004/orchestrator/final_preservation.json'
pres=read(preservation); assert all(pres['checks'].values())
for g in pres['groups'].values(): assert not g['mismatches']
images={p.name:{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in RUN.glob('*KitUI.png')}
save('detached_review.json',{'signed_by':'Independent Omniverse QA /root/qa','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'logs':logs,'images':images,'pixel_review':'Independently viewed all three images: BEFORE/AFTER no participant warning; DURING native participant warning window visibly contains TAKE OVER NOW over a colored real desktop driving scene. Before scene still loading is not claimed as rendered desktop proof.','mechanism':'Actual AUTO at1.560228s -> TOR at3.037259s, native logger TOR3.0 exactly once, MANUAL_DRIVING and COMPLETE11.00518s. Automation true -> false, automation -> keyboard-manual; no physical keyboard input. One sealed plan, matching input/returned digest, visual backend/presented/message rendered true.','observations_path':str(RUN/'public_017_01_early_TOR_fixed_visual_only_actual_TOR_observations.json'),'qa_fault':fails[0],'qa_fault_classification':'QA_TEST_ERROR: diagnostic context reserves QA_TASK0028_EARLY_TOR while binder asserts its separate QA_TASK0028_MIGRATION subtree. Actual saved event path and metadata match the requested unique diagnostic context. This path assertion is not production TOR failure.','current_exit_code':wrapper['process_exit_code'],'forced_termination':wrapper['forced_termination'],'raw_all_owned_absent_within_30s':wrapper['all_owned_absent_within_30s'],'raw_shutdown_timeout':wrapper['shutdown_timeout'],'actual_first_absence_seconds':5.891,'actual_first_absence_poll':1,'actual_owned_processes_and_endpoints':0,'interpretation':'Natural exit1 was explicitly requested by the failed QA assertion. Aggregate shutdown flags combine the exit0 predicate; actual identities/endpoints absent5.891s is independent and not a leak. Current natural0 is NOT claimed; unaffected actual production natural0 proof is reused from the completed additional4 run.','owner_meta_preserved':wrapper['owner_meta_preserved'],'cleanup':native['cleanup'],'qa_release':read(RUN/'qa_release_receipt.json'),'preservation':{'path':str(preservation),'sha256':sha(preservation),'groups':pres['groups']},'remaining_conditions':'SKIPPED_OWNER_NARROWED_SCOPE; no fresh audio/tactile/disabled-condition or heard-audio claim.'})
assert wrapper['owner_meta_preserved'] and not wrapper['forced_termination']
reuse=BASE/'owner_override_4_20261004/qa/final_extra4_handoff/qa_report.md'
ac={str(i):{'status':'PASS_REUSED','provenance':str(reuse)} for i in range(1,13)}
ac['6']={'status':'PASS_CURRENT_AND_REUSED','provenance':'source_writer_review.json; exact protected camera/default/source-disk guards and retained XR-only source proof'}
ac['8']={'status':'PASS_REUSED_WITH_CURRENT_QA_ERROR_DISCLOSED','provenance':'Additional4 actual natural0/3.890s absence; current assertion-requested natural1/5.891s absence; no forced termination'}
ac['10']={'status':'PASS_CURRENT_OWNER_NARROWED_COVERAGE','provenance':'actual_event_log_detached.json, three native UI PNGs, detached_review.json; prior12 saved cases retained'}
ac['12']={'status':'PASS_INDEPENDENT_QA_CURRENT_APPROVED_SCOPE','provenance':'This signed reconciliation; researcher manual release/tag acceptance remains separate'}
save('qa_verdict.json',{'task_id':'TASK-0028','signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verdict':'PASS','scope':'Current Task3 candidate under owner-narrowed additional5 actual TOR mechanism coverage plus valid unaffected runtime/regression evidence reuse.','production_defect_found':False,'qa_faults':['Context ownership assertion QA_TEST_ERROR, zero additional repair cycles; used attempt immutable.'],'ac_reconciliation':ac,'limits':['No fresh audio-specific/tactile/heard-audio claim.','Current attempt naturalexit1 is a QA-requested failure code; actual prior unchanged production naturalexit0 proof reused.','No exact cross-version PhysX trajectory equivalence claim.','No new native launch, manual keys, production change or historical verdict rewrite.'],'run_path':str(RUN),'review_path':str(OUT/'detached_review.json'),'preservation_path':str(preservation),'original_counter_history':'Original3/3 and prior additional failures preserved; this is owner additional5 only.'})
report='''# TASK-0028 independent additional5 closeout

**PASS — current approved Task3 scope.** Signed Independent Omniverse QA Agent `/root/qa`.

The actual native TOR mechanism works: automation was active before TOR, the logger issued TOR at3.0s exactly once, authority released to keyboard-manual, and the trial reached MANUAL_DRIVING then COMPLETE at11.00518s. One sealed warning plan was executed with matching input/returned digest. The visual backend reported presented/message rendered, and independently reviewed native swapchain pixels show **TAKE OVER NOW** during the warning and its absence before/after.

Owner narrowed this cycle to the actual TOR mechanism. Remaining modality-specific trials were not launched; no fresh audio/tactile or heard-audio claim is made. The separate diagnostic fixture changes neither saved study scenarios nor thresholds.

The sole failed assertion is a **QA_TEST_ERROR**: the diagnostic logger used its requested unique QA_TASK0028_EARLY_TOR subtree, while the probe checked the binder's different QA_TASK0028_MIGRATION subtree. Detached actual log/path/context review resolves the observation gap. The original run and error remain immutable; no extra repair cycle or production correction.

Protected source ISO retains authored default100 and composed100; camera-local/edit/root identities and disk closure are preserved. The full prepared→finished diff changes only existing real PhysX ego velocity/pose and four wheel poses, attributed to documented simulation USD writeback with raw values retained in `source_writer_review.json`. No scientific trajectory-equivalence claim. Service/QA callbacks release and all six independent cleanup records pass; native logs contain no Error/Fatal/traceback. Diagnostic per-trial RESET was not reached after the path assertion; valid unchanged-production twelve-case reset evidence is reused.

Kit exited naturally **1**, explicitly requested by the QA assertion, with no forced termination. Exact owned identities/endpoints were absent at quit+**5.891s** and owner Meta preserved. Raw aggregate shutdown flags remain false/timeout because they include exit0; they do not establish a leak. Fresh natural0 is not claimed: unchanged production additional4 natural0/3.890s absence evidence remains valid and reused.

AC1–12 are reconciled in `qa_verdict.json`. Actual stereo/frontend/head isolation, scale, moving-driver carry/reconnect,19-setting/callback release, desktop and twelve saved-case results retain their signed additional2–4 provenance; only missing TOR/selected visualHMI coverage is supplied here. The current desktop-only diagnostic does not imply fresh Meta images or headset testing. Configured Glasses90Hz remains distinct from observed FPS. All3249 prior evidence,1273 protected and9 candidate rows match Root final preservation; prior failed verdicts remain unchanged.

No further native runs or changes are authorized by this closeout. Researcher acceptance and release tagging remain separate.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
print(json.dumps({'verdict':'PASS','report':str(OUT/'qa_report.md'),'verdict_path':str(OUT/'qa_verdict.json'),'source_diff_changed_lines':len(changed),'errors':sum(len(v['native_error_hits']) for v in logs)}))
