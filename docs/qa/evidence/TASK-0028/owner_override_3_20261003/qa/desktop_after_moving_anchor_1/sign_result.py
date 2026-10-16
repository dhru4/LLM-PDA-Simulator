"""Detached completed desktop-after QA review."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
BASE=Path(__file__).resolve().parent
RUN=BASE/'desktop_smoke/20261004T053806933948Z-5f93a600551740f8b8f7ef0d662b3ede'
ROOT=Path('D:/ov/LLM-PDA-Simulator')
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
state=load(RUN/'native_evidence.json');wrapper=load(RUN/'wrapper.json')
assert len(state['checks'])==24 and all(v['passed'] for v in state['checks']+state['cleanup'])
assert wrapper['process_exit_code']==0 and wrapper['all_owned_absent_within_30s'] and not wrapper['remaining_owned'] and wrapper['owner_meta_preserved'] and wrapper['shared_profile_rows_match']
errors=[line for line in (RUN/'kit_run.log').read_text(encoding='utf-8',errors='replace').splitlines() if '[Error]' in line or 'Traceback (most recent' in line or '[Fatal]' in line]
assert not errors
graph=load(RUN/'complete_enabled_graph.json')
old=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/desktop_after_initial_view_1/desktop_smoke/20261004T000433332444Z-ca62cc931b0a4f5c85785aec89e5e9ef/complete_enabled_graph.json'
assert graph['receipt_subset_matches'] and graph['rows']==load(old)['rows']
result={'status':'PASS','scope':'Existing current-candidate normal desktop-after basic play/stop/reopen/source/ISO/cleanup; not full saved migration matrix.',
 'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),'run_id':state['run_id'],
 'checks':24,'failed':[],'native_errors':errors,'natural_exit_code':wrapper['process_exit_code'],'forced':wrapper['forced_termination'],
 'owned_process_endpoint_absence_seconds':wrapper['owned_shutdown_samples'][-1]['quit_elapsed_seconds'],'owner_Meta_preserved':wrapper['owner_meta_preserved'],
 'source':'Only owner-approved exact desktop RenderProduct resolution presentation difference; public stage/context/dimensions corroborated. Every other authored opinion/ISO/edit target/ego-camera exact; disk closure+UsdUtils agreement.',
 'graph':{'enabled_count':graph['enabled_count'],'receipt_subset_matches':True,'outside214_count':graph['outside_receipt_count'],'all_actual_rows_identical_to_previous_reviewed_desktop_graph':True,'prior_path':str(old),'prior_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'payload_limit':'Full prior uiapp archive payload hash NOT_CAPTURED; exact frozen narrow registry-link/config authority and old shared rows retained.'},
 'remaining':'11 exact saved functional migration cases plus corrected m7 selectedCondition rawNone retention case; no external provider/adversarial expansion.'}
(RUN/'scoped_desktop_after_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(RUN/'qa_report.md').write_text('PASS — current desktop-after basic QA. All24 checks, play/stop/reopen, exact scientific source/ISO/edit target/ego-camera and disk/UsdUtils guards passed; only the existing exact desktop presentation-resolution exception applied with public viewport ownership proof. Native logs contain no Error/traceback. Natural exit0; exact owned processes/endpoints absent8.266s after conservative quit marker; owner Meta preserved. Actual216 enabled graph rows exactly match the previously reviewed desktop graph, including five explicitly attributed outside214 entries (uiapp full prior archive payload remains uncaptured). This does not pass the unexecuted saved-case migration matrix.\n',encoding='utf-8')
print(json.dumps({'status':'PASS','path':str(RUN/'qa_report.md'),'owned_absence_seconds':result['owned_process_endpoint_absence_seconds']}))
