"""Read existing evidence and independently hash preservation; never launch runtime."""
import hashlib,json,runpy
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path('D:/ov/LLM-PDA-Simulator')
OUT=Path(__file__).resolve().parent
BASE=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003'
RUN=BASE/'qa/manual_normal_owner_1/runs/20261004T014035473131Z-107b3b801d124002b16fc19a31a0375f'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,v):(OUT/name).write_text(json.dumps(v,indent=2),encoding='utf-8')
ns=runpy.run_path(str(BASE/'qa/candidate_initial_view_acceptance_1/run_tier1_initial_view_pin1.py'))
ns['scope'].__globals__['OUT']=OUT
ns['scope']('final_protected_source_scope.json')
snapshot=read(BASE/'prior_task3_snapshot.json')
rows=[{'path':r['path'],'expected':r['sha256'],'actual':sha(Path(r['path']))} for r in snapshot['files']]
failed=[r['path'] for r in rows if r['expected']!=r['actual']]
write('prior787_final.json',{'count':len(rows),'failed':failed,'rows':rows})
assert len(rows)==787 and not failed
w=read(RUN/'wrapper.json');n=read(RUN/'native_evidence.json')
sample=w['owned_shutdown_samples'][0]
assert w['shutdown_timeout'] is True and sample['actual_poll'] is None
assert sample['quit_elapsed_seconds']==31.625 and len(sample['remaining_owned'])==5
write('shutdown_failure_excerpt.json',{'app_quit_request':n['app_quit_request'],'sample':sample,
 'termination_kind':w['termination_kind'],'process_exit_code':w['process_exit_code'],
 'forced_termination':w['forced_termination'],'all_owned_absent_within_30s':w['all_owned_absent_within_30s']})
late=read(BASE/'orchestrator/manual_retry_final_process_inventory.json')
write('late_process_observation_reference.json',{'source':str(BASE/'orchestrator/manual_retry_final_process_inventory.json'),
 'sha256':sha(BASE/'orchestrator/manual_retry_final_process_inventory.json'),'record':late,
 'basis':'Orchestrator read-only OS observation; late absence cannot pass the 30s gate. All 33 exact identities and endpoints are not remeasured here.'})
cleanup=[{'name':r['name'],'passed':r['passed']} for r in n['cleanup']]
verdict={'verdict':'FAIL','signed_by':'Independent Omniverse QA Agent /root/qa',
 'signed_utc':datetime.now(timezone.utc).isoformat(),'task':'TASK-0028','cycle':'same owner override extra1/1; original 3/3 history unchanged',
 'classification_recommendation':'UNKNOWN','classification_reason':'Actual shutdown acceptance failure established; available evidence does not distinguish application, vendor runtime, or environment cause.',
 'first_failing_tier':'Current monitored head/runtime acceptance, shutdown boundary',
 'failed_assertion':'Kit, every genuinely owned descendant, and owned endpoints absent within quit_request +30 seconds',
 'expected':'Natural process termination and owned process/endpoint absence by +30s',
 'observed':{'quit_elapsed_seconds':31.625,'actual_poll':None,'remaining_owned_pids':[r['ProcessId'] for r in sample['remaining_owned']],
 'endpoint_rows':len(sample['endpoints']) if 'endpoints' in sample else 'See exact preserved shutdown sample',
 'forced_termination':False,'eventual_process_exit_code':'NOT_CAPTURED'},
 'run_path':str(RUN),'cleanup_checks':cleanup,'candidate_callbacks':n['candidate_release'],'qa_release':n['qa_release'],
 'positive_scope':['Actual native both-eye color and actual Meta frontend cockpit/road/traffic scene','Owner-confirmed rotation with changed public orientation and genuine eye images',
 'Changed ordinary head translation; translation-only raster effect and metric gain NOT_PROVEN','Paused authored source/ISO/ego-camera guards and source disk closure passed',
 'Native inactive; 19 settings restored; exact public named candidate callbacks 3 to 0; QA callbacks 2 to 0; stage closed'],
 'reuse':{'offline':'Independent 151 readiness, 383 units, validators, deterministic builds and 8 dry runs PASS on unchanged 9-file candidate',
 'desktop':'Current candidate prior basic desktop-after PASS only; no full scientific baseline inference'},
 'preservation':{'protected':1273,'prior_evidence':230,'candidate':9,'historical_task3':787,'mismatches':0},
 'scale_finding':{'source':str(BASE/'research/manual-head-scale-assessment-r1.md'),'sha256':sha(BASE/'research/manual-head-scale-assessment-r1.md'),
 'interpretation':'Observed relativeFalse/factor1, unit physical-to-virtual gain and stage MPU0.01 imply 100-fold metric mapping discrepancy under documented physical-metre contract. Rendered translation gain was not independently measured; Up Arrow changed pitch between phases.'},
 'not_executed':['Genuine PhysX driver carry','Reconnect/two-session and tracking-loss edges','Full applicable scientific/provider/config/lifecycle runtime matrix','Final desktop-after this manual run'],
 'owner_meta':'Owner PID27884 preserved in wrapper and later Root OS observation; Glasses configured90Hz is not measured frame rate.',
 'route_suggestion':'Orchestrator owner review; no automatic repair, additional launch or commit authorized. Preserve exact shutdown and scale evidence for any future separately authorized decision.'}
write('qa_verdict.json',verdict)
report='''# Independent Task3 final cycle verdict: FAIL

Same owner extra cycle 1/1; original three-cycle history is unchanged. No release/manual readiness or commit approval.

The required shutdown gate failed. After quit at 01:47:27.316962Z, the wrapper observed the same Kit32224 and four owned children, with eight owned endpoint rows, at **quit +31.625s**; actual Popen poll was null. No forced termination occurred. Eventual exit code is NOT_CAPTURED. Cause classification is **UNKNOWN**, pending owner/Orchestrator review; this is an actual failed gate, not a probe-only collection gap. See [exact excerpt](shutdown_failure_excerpt.json) and the current run's wrapper.json.

Native both-eye color and the actual Meta frontend cockpit/road/traffic scene were established. The owner reported “Done — the view rotated”; public orientation and eye-image changes corroborate rotation. Ordinary head translation changed from [0,1.7,0] to [18.9367218,1.7,2.8860357]. The owner qualified W movement as barely noticeable and also used Up Arrow, so translation-only raster response and metric gain do not pass from these images. Research's documented unit-mapping assessment identifies a 100-fold metric scaling inference (relativeFalse/factor1, unit gain, source MPU0.01), with descriptor-contract/version and rendered-eye measurement caveats; no tuning or correction was performed.

Authored source/ISO, ego-camera/world guards, frozen disk closure, native inactive, 19 original setting values/types, candidate named callbacks3→0, QA callbacks2→0 and stage close passed. These positives do not pass process shutdown. Root's later 01:51:45Z OS inventory finds Kit/Hub absent and owner Meta27884 present; late absence does not repair the deadline failure. See [late observation provenance](late_process_observation_reference.json).

Independent final hashes match all1273 protected,230 prior evidence,9 candidate and787 preserved historical Task3 rows. Fresh151/full383/validators/deterministic-build/dry-run proof and earlier current-candidate basic desktop-after PASS remain reusable; neither constitutes full scientific runtime acceptance. Genuine PhysX driver carry, reconnect/tracking loss, the full applicable scientific/provider/config/lifecycle matrix and final desktop-after this run are **NOT_EXECUTED after the failed tier**. Configured Glasses90Hz is distinct from measured FPS.

Signed: Independent Omniverse QA Agent /root/qa. Stop this cycle for owner review. No further launch, new cycle, production repair or commit.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
print(json.dumps({'verdict':'FAIL','report':str(OUT/'qa_report.md'),'preservation_mismatches':0,'cleanup':cleanup}))
