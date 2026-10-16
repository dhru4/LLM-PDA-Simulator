"""Read-only completed-run analysis and independent verdict. No runtime calls."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import run_tier1

HERE=Path(__file__).resolve().parent
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v): Path(p).write_text(json.dumps(v,indent=2),encoding='utf-8')
run_tier1.scope('scope_final.json')
run=read(HERE/'current_native_run.json')
OUT=Path(run['out'])
native=read(OUT/'native_evidence.json');wrapper=read(OUT/'wrapper.json');cleanup=read(OUT/'delayed_cleanup.json')
log=(OUT/'kit_run.log').read_text(encoding='utf-8-sig',errors='replace')
errors=[{'line':i+1,'text':line} for i,line in enumerate(log.splitlines()) if re.search(r'\[(Error|Fatal)\]',line,re.I)]
write(OUT/'error_lines.json',errors)
failure={'tier':2,'assertion':'candidate_start_viewing_native_stage_override_exact_false','classification':'API_ASSUMPTION_ERROR','production_location':'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py:175','message':native['exceptions'][0]['message'],'utc':native['exceptions'][0]['utc'],'native_before':native['native_before']['resolved_vr']['matteObject/overrideStage'],'carb_transient_before':{'path':'/xr/profile/vr/matteObject/overrideStage','value':native['settings_before']['/xr/profile/vr/matteObject/overrideStage'],'type':'NoneType'},'rejected_native_return':{'status':'NOT_CAPTURED','reason':'First collector retained pre-activation native getter and exception, not the return inside production guard.'},'immediate_post_set_carb_readback':{'status':'NOT_CAPTURED','reason':'start_viewing raised before successful activation status snapshot.'},'resolution_location':'NOT_CAPTURED','cause_scope':'Exact native resolution mechanism is unresolved; no inference that pre-activation value equals rejected value. No QA settings writes or replacement getter.'}
write(OUT/'first_failure_excerpt.json',failure)
verdict={'task_id':'TASK-0028','qa_cycle':0,'verdict':'FAIL','signed_role':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),'classification':'API_ASSUMPTION_ERROR','first_failure':failure,'tier1':'PASS','tier2':'FAIL','tier3':'NOT_EXECUTED','tier4':'NOT_EXECUTED','run_id':run['run_id'],'raw_log':str(OUT/'kit_run.log'),'raw_log_sha256':hashlib.sha256((OUT/'kit_run.log').read_bytes()).hexdigest(),'natural_exit':wrapper['termination_kind'],'kit_exit_code':wrapper['process_exit_code'],'forced_cleanup':False,'observed_owned_identities':cleanup['examined_count'],'remaining_owned':cleanup['remaining_owned'],'owned_endpoints':cleanup['owned_endpoints'],'owner_meta_preserved':wrapper['owner_meta_preserved'],'source_preservation':'PASS narrow pre-activation/failure teardown only','settings_restored_count':len(native['settings_before']),'candidate_callbacks':native['candidate_release'],'qa_callbacks':native['qa_release'],'captures_requested':len(native['capture_requests']),'metavr_live_queries':'NOT_EXECUTED','meta_stereo_scene':'NOT_EXECUTED','head_motion_ego_isolation':'NOT_EXECUTED','actual_physx_driver_carry':'NOT_EXECUTED','desktop_after':'NOT_EXECUTED strict tier stop','repeated_sessions_tracking_edges':'NOT_EXECUTED','preservation_rows':1273,'candidate_hashes':6,'raw_error_line_count':len(errors),'new_exceptions_or_waivers':False,'repair_counter_consumed':0,'route_recommendation':'Research: exact supported native token/persistence/transient setting resolution; retain exact-false safety gate, then bounded approved Implementation and fresh PreQA. QA did not repair production.'}
write(HERE/'qa_verdict.json',verdict)
print(json.dumps({'verdict':'FAIL','classification':verdict['classification'],'first_failure':failure['message'],'error_lines':errors,'owned_remaining':len(cleanup['remaining_owned']),'endpoints':len(cleanup['owned_endpoints']),'scope':'1273 preserved + 6 candidate hashes matched'},indent=2))
