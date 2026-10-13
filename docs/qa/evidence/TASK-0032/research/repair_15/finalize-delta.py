"""Safe code-source receipt and research-only append. Never opens capture/proof artifacts."""
import hashlib,json
from pathlib import Path
root=Path('D:/ov/LLM-PDA-Simulator')
out=root/'docs/qa/evidence/TASK-0032/research/repair_15'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
cp_path=root/'docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json'
cp=json.loads(cp_path.read_text(encoding='utf-8'))
diff=[p for p,x in cp['files'].items() if digest(root/p)!=x['sha256']]
if diff:raise RuntimeError('Source differs; stop without append')
reports=['capture_blocker_proposal.md','code_delivery_trace.md','warning_adapter_design_checkpoint.md']
sources=['extension/llm_pda.simulator/llm_pda_simulator/event_scheduler.py',
         'extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py',
         'extension/llm_pda.simulator/llm_pda_simulator/hmi.py',
         'extension/llm_pda.simulator/llm_pda_simulator/study_service.py',
         'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py',
         'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py',
         'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py',
         'clients/xr_gateway/protocol.js','clients/xr_participant/media.js',
         'clients/xr_participant/app.js','clients/xr_participant/panel.js']
obs={'task_id':'TASK-0032','cumulative_cycle':15,
     'report_hashes':{p:digest(out/p) for p in reports},
     'source_checkpoint_sha256':digest(cp_path),'source_count':len(cp['files']),'source_differences':diff,
     'inspected_repository_sources':{p:digest(root/p) for p in sources},
     'capture_observation_provenance':'QA safe message only; wrong foreground pixels from selected Kit Window,3.201s, stopped beforeSTART',
     'removed_image_or_proof_accessed':False,'runtime_ui_or_tests_executed':False,'production_changes':False,
     'code_conclusion':'No explicit repository executed-HMI to native XR GUI layer or browser warning bridge',
     'vendor_internal_pixel_inclusion':'UNKNOWN',
     'renderer_prerequisite':'Public XRSceneView/UiContainer candidates documented; not present in inspected installed extension roots; exact compatible package contract required before code',
     'new_production_scope_approved_by_research':False,
     'owner_direction':'Implement missing warning path and focusedcheck; samecycle15; Root exactdesignapproval required'}
obs_path=out/'code-and-capture-observations.json'
obs_path.write_text(json.dumps(obs,indent=2)+'\n',encoding='utf-8')
manifest=root/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 7. Research / Solution Design');end=before.index(b'## 8. Orchestrator design decision',start)
addition=('### Cycle15 preSTART capture blocker and owner-requested code trace\n\n'
          'QA safe receipt reports selected ownedKitWindow returned foregroundCodex pixels in3.201s; stopped '
          'beforeSTART and removed only unusable image because proofpreview was incidentally included. Research '
          'did not access/recover image/proof. Capture capability UNKNOWN, no warning finding. Proposal only: '
          'precredential qualification, refresh unique returnedtarget, reviewed publicactivate_window thenfresh '
          'capture, actualpixelidentity/end-to-endcoverage required; not a provedfix/newbackend or automatic16. '
          'capture_blocker_proposal.md SHA256 '+digest(out/reports[0])+'.\n\n'
          'Owner additionally requests readonly codecheck, then implementing missingXRwarningpath andfocusedQA '
          'within same15. Source trace: TOR executes existingpreparedplan through HMI; visualbackend is ordinary '
          'ui.Window Label/visible/simulationexpiry. Task7 owns emptyGUIlayers; protocol has lifecycleflags only; '
          'browser SDK.render thenparticipantpanels supplies no warning. Explicit repository warningXRbridge '
          'absent; closedvendor pixelinclusion remainsUNKNOWN. code_delivery_trace.md SHA256 '+digest(out/reports[1])+'.\n\n'
          'Native-only executedHMI-view architecture proposed without network/JSwarning/timer/decider/science '
          'change. Installedpublic XRGuiLayer/registry/USDlayer support ownership, notWindowbinding. Official '
          'XRSceneView/UiContainer route documented but exactrenderer packages absent from inspectedinstalled '
          'roots; require bounded officialpackage/dependency staticverification before finalscope/code. '
          'warning_adapter_design_checkpoint.md SHA256 '+digest(out/reports[2])+'. '
          'Evidence code-and-capture-observations.json SHA256 '+digest(obs_path)+'. All51 source hashes '
          'unchanged; no runtime/UI/capture/test/production action. Root owns exactdesign/acquisition review; '
          'no unsupportedimport, layername or automatic16.\n\n').encode('utf-8')
if manifest.read_bytes()!=before:raise RuntimeError('Manifest changed; reread before append')
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
receipt={'reports':obs['report_hashes'],'observations_sha256':digest(obs_path),
         'manifest_before_sha256':sha(before),'manifest_after_sha256':sha(after),
         'prefix_before_section7_unchanged':after[:start]==before[:start],
         'sections8_onward_unchanged':after[after.index(b'## 8. Orchestrator design decision',start):]==before[end:],
         'source_count':len(cp['files']),'source_differences':diff}
(out/'delta-section7-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
