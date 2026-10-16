"""Fixed safe HMI projection/hashes only, no simulator import or execution."""
import hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=ROOT/'docs/qa/evidence/TASK-0032/research/repair_14'
RUN=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_14/browser_run'
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):return sha(p.read_bytes())
cp_path=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json'
cp=json.loads(cp_path.read_text(encoding='utf-8'))
diff=[p for p,x in cp['files'].items() if file_sha(ROOT/p)!=x['sha256']]
index=json.loads((RUN/'scientific_logs.json').read_text(encoding='utf-8'))
events_path=RUN/next(x['copy'] for x in index if x['copy'].endswith('events.json'))
data=json.loads(events_path.read_text(encoding='utf-8'))
warning=data['condition_snapshot']['warning'];visual=warning['modalities']['visual_text']
configuration={'warning_enabled':warning['enabled'],'message_enabled':warning['message']['enabled'],
               'message_is_approved_takeover':warning['message']['text']=='TAKE OVER NOW',
               'visual_text_enabled':visual['enabled'],'visual_duration_s':visual['duration_s']}
configuration['tor']=[{'enabled':e['enabled'],'release_automation':e['action']['release_automation'],
                       'trigger_type':e['trigger']['type'],'trigger_value':e['trigger']['value']}
                      for e in data['scenario_snapshot']['events'] if 'release_automation' in e['action']]
execution=[]
for e in data['events']:
    if e['event_type']=='takeover_request_issued':
        execution.append({'event_type':'takeover_request_issued','trial_time_s':e['trial_time_s']})
    elif e['event_type']=='warning_plan':
        hmi=e['details']['hmi_execution']
        execution.append({'event_type':'warning_plan','trial_time_s':e['trial_time_s'],
                          'presented':hmi['presented'],'message_text_rendered':hmi['message_text_rendered'],
                          'visual_text_backend':hmi['backend_status'].get('visual_text'),
                          'message_is_approved_takeover':hmi['message']=='TAKE OVER NOW'})
target=datetime.fromisoformat('2026-10-09T17:19:06.707+00:00').timestamp()
before=None;after=None
for line in (RUN/'native_samples.ndjson').open(encoding='utf-8'):
    row=json.loads(line)
    if row['utc']<=target:before=row
    elif after is None:after=row;break
def safe_native(row):
    return {key:row.get(key) for key in ('utc','runtime_state','trial_state','time_s','warning_visible','xr_enabled','xr_display')}
sources=[ROOT/'extension/llm_pda.simulator/llm_pda_simulator/hmi.py',
         ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py',
         ROOT/'clients/xr_participant/media.js',ROOT/'clients/xr_participant/app.js',
         RUN/'browser/running.jpg',RUN/'browser/running.json',RUN/'gui_shape_admitted.json',
         RUN/'native_samples.ndjson',events_path]
report=OUT/'hmi_visibility_proposal.md'
obs={'task_id':'TASK-0032','cumulative_cycle':14,'purpose':'Read-only HMI proposal; no new execution',
     'report_sha256':file_sha(report),'source_checkpoint_sha256':file_sha(cp_path),'source_count':len(cp['files']),
     'source_differences':diff,'sources':{str(p.relative_to(ROOT)).replace('\\','/'):file_sha(p) for p in sources},
     'actual_configuration_projection':configuration,'actual_execution_projection':execution,
     'native_bracketing_samples':[safe_native(before),safe_native(after)],
     'screenshot_inspection':'Both decoded cockpit/highway views and compact Running panels; takeover warning not visible',
     'decoded_source_frame_time':'NOT_AVAILABLE','exact_render_cause':'UNKNOWN',
     'proposed_production_scope':'NONE until evidence distinguishes actual rendering boundary',
     'future_acquisition_authorized':False,
     'installed_public_source_hashes':{
       'omni.kit.xr.core-109.1.0/scripts/xr_component_base/xr_gui_layer_component_base.py':'7a8cc0033168ed5b02570c756492cc14ac27191b7cbc7abc085a3a10be0bba74',
       'omni.kit.xr.core-109.1.0/test_utils/xr_vr_test_case.py':'47a7be081085074e5f5b673bdd796d1ae9ad512595024bde9611eac8855371b2'},
     'public_docs':['https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/custom-tools.html',
                    'https://docs.omniverse.nvidia.com/kit/docs/omni.kit.scene_view.xr_utils/1.0.2/Overview.html'],
     'documented_latest_ui_container_installed_support':'NOT_ESTABLISHED; not recommended as an immediate implementation API',
}
obs_path=OUT/'safe-observations.json';obs_path.write_text(json.dumps(obs,indent=2)+'\n',encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before_bytes=manifest.read_bytes();start=before_bytes.index(b'## 7. Research / Solution Design');end=before_bytes.index(b'## 8. Orchestrator design decision',start)
addition=(
    '### Cycle14 new HMI pixel-visibility uncertainty: proposal and stop\n\n'
    'Research inspected running.jpg: both cockpit/highway views plus compactRunning panels, no takeover '
    'warning. Native bracketing observations show visible/presented at time6.282/6.547; screenshot host '
    'time is not decoded-source-frame time. Actual scenario/condition/execution show enabledTOR3s, '
    'automation release and enabled TAKEOVER visual warning4s. No scenario configuration defect inferred. '
    'HMI backend is an ordinary omni.ui.Window, present() returnsTrue after setting visible; rendered '
    'flags are not pixel-readback. Task7 owns empty nativeGUI layers and draws browser participant panels '
    'after SDK media, but neither proves exclusion/occlusion/latency. Exact cause UNKNOWN.\n\n'
    'RECOMMEND_DESIGN_REVIEW for a bounded future helper/evidence-only paired nativeWindow/XR-source '
    '(if supported) and decoded stereo pixel capture using unchanged fixture/duration/source. No guessed '
    'renderer, GUI-layer enable, browser-warning reimplementation or science/copy modification. A later '
    'Task7-local presentation adapter requires separate installed-public-API and ownership/scope review '
    'only after evidence identifies its boundary. Current proposal research/repair_14/'
    'hmi_visibility_proposal.md SHA256'+file_sha(report)+'; safe-observations.json SHA256'+file_sha(obs_path)+
    '. Current51 source pin'+file_sha(cp_path)+' checked, differences='+str(diff)+'. '
    'No test/runtime/browser action or production edit. Report/stop; no automatic15 or waiver of remaining '
    'IWER/Meta native/security/confidence obligations.\n\n'
).encode('utf-8')
if manifest.read_bytes()!=before_bytes:raise RuntimeError('Manifest changed; reread before section7 append')
after_bytes=before_bytes[:end]+addition+before_bytes[end:];manifest.write_bytes(after_bytes)
receipt={'report_sha256':file_sha(report),'observations_sha256':file_sha(obs_path),
         'manifest_before_sha256':sha(before_bytes),'manifest_after_sha256':sha(after_bytes),
         'prefix_before_section7_unchanged':after_bytes[:start]==before_bytes[:start],
         'sections8_onward_unchanged':after_bytes[after_bytes.index(b'## 8. Orchestrator design decision',start):]==before_bytes[end:],
         'source_count':len(cp['files']),'source_differences':diff}
(OUT/'section7-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
