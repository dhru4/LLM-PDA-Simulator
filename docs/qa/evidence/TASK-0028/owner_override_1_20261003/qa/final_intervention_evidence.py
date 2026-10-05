"""Read-only final evidence assessment; no native/app actions or QA reruns."""
import hashlib,json,runpy
from pathlib import Path
QA=Path(__file__).resolve().parent
BASE=QA/'candidate_initial_view_acceptance_1'
OUT=QA/'final_intervention_handoff';OUT.mkdir(exist_ok=False)
module=runpy.run_path(str(BASE/'run_tier1_initial_view_pin1.py'))
module['scope'].__globals__['OUT']=OUT;module['scope']('final_protected_source_scope.json')
snapshot=json.loads((QA.parent/'prior_task3_snapshot.json').read_text())
rows=[{'path':r['path'],'expected':r['sha256'],'actual':hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()} for r in snapshot['files']]
assert len(rows)==787 and all(r['expected']==r['actual'] for r in rows)
(OUT/'prior787_final.json').write_text(json.dumps({'count':787,'mismatches':[],'rows':rows},indent=2))
run=QA/'head_observation_1/runs/20261004T001546071932Z-52eb97903acb4f859cac770ac18412a3'
n=json.loads((run/'native_evidence.json').read_text());w=json.loads((run/'wrapper.json').read_text())
errors=[line for line in (run/'kit_run.log').read_text(encoding='utf-8',errors='replace').splitlines() if '[Error]' in line or '[Fatal]' in line or 'Traceback (most recent call last)' in line]
fps=[s['status']['status/fps'] for s in n['samples'] if type(s['status'].get('status/fps')) in (int,float)]
sourcechecks=[c for c in n['checks'] if c['name'].startswith('source_immutable_')]
result={'signed_by':'Independent Omniverse QA Agent','overall_task3_verdict':'FAIL','classification':'ENVIRONMENT_ERROR / REQUIRED_INPUT_INTERVENTION','candidate_production_defect_established':False,
 'first_remaining_assertion':'actual_public_head_pose_changed_rotation; one supported41ms Right press, no observed orientation change; no further keys',
 'run':str(run),'native_error_rows':errors,'samples':len(n['samples']),'instrumented_fps_range':[min(fps),max(fps)] if fps else None,'configured_device_refresh_hz':90,
 'cleanup':n['cleanup'],'source_guard_checks':sourcechecks,'qa_release':n.get('qa_release'),'natural_kit_exit':w['process_exit_code'],
 'termination_kind':w['termination_kind'],'owned_birth_count':len(w['process_history']),'owned_absent_within30':w['all_owned_absent_within_30s'],'owned_absence_seconds':w['owned_shutdown_samples'][-1]['quit_elapsed_seconds'],
 'remaining_owned':w['remaining_owned'],'owned_endpoints':w['owned_shutdown_samples'][-1]['owned_endpoints'],'ambiguous_endpoints':w['owned_shutdown_samples'][-1]['ambiguous_endpoints'],
 'owner_frontend_preserved':w['owner_meta_preserved'],'owner_frontend_after':w['owner_meta_after'],'owner_frontend_disappearance':'UNKNOWN cause; exact preexisting3308 absent after retry; QA issued no ownerquit/kill/relaunch',
 'full_qa_readiness':False,'remaining_not_executed':['head rotation/translation view effects and ego isolation','real PhysX driver carry','reconnect/tracking loss/two sessions acceptance','eleven saved scientific cases + m7 rawNone retention','applicable config/provider/lifecycle adverse fixtures/full scientific baseline'],
 'passed_scopes':['fresh151 gate/full383 automated/validators/build/dryruns','candidate once-only initial view + both-eye scene color','contemporaneous Meta frontend scene visual attempt1','current desktop-after basic24checks/natural0','strict source/ISO and actual19 restoration/candidate3to0/QA2to0 in both head attempts'],
 'history':'original3/3TRIPPED preserved; one owner extra1/1 stopped at input intervention, no automatic reruns','qa_faults_cost':0}
(OUT/'qa_verdict.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:result[k] for k in ('overall_task3_verdict','classification','owned_birth_count','owned_absence_seconds','owner_frontend_preserved','native_error_rows','instrumented_fps_range')}))
