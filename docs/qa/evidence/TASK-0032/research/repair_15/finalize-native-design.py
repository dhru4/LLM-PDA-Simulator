"""Finalize exact static package/design receipt and section7, no downloaded code execution."""
import json,hashlib
from pathlib import Path
root=Path('D:/ov/LLM-PDA-Simulator');out=root/'docs/qa/evidence/TASK-0032/research/repair_15'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
cp_path=root/'docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json'
cp=json.loads(cp_path.read_text(encoding='utf-8'));diff=[p for p,x in cp['files'].items() if digest(root/p)!=x['sha256']]
if diff:raise RuntimeError('Source differs before handoff')
report=out/'native_warning_view_design.md'
packages_path=root/'logs/xr-task7-warning-dependency-static/package-acquisition-receipt.json'
packages=json.loads(packages_path.read_text(encoding='utf-8'))
obs={'task_id':'TASK-0032','cumulative_cycle':15,'report_sha256':digest(report),
     'disposition':'RECOMMEND_DESIGN_REVIEW','no_remaining_static_api_blocker':True,
     'source_checkpoint_sha256':digest(cp_path),'source_count':51,'source_differences':diff,
     'core_readonly_before_hashes':{p:digest(root/p) for p in ['extension/llm_pda.simulator/llm_pda_simulator/hmi.py','extension/llm_pda.simulator/llm_pda_simulator/study_service.py']},
     'official_packages':packages,'acquisition_receipt_sha256':digest(packages_path),
     'native_or_browser_or_downloaded_code_executed':False,'packages_installed':False,
     'proposed_scope':{'modified':['extension/llm_pda.simulator/llm_pda_simulator/hmi.py','extension/llm_pda.simulator/llm_pda_simulator/study_service.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','app_exts/llmpda.xr.participant/config/extension.toml','tests/test_xr_interface_composition.py'],
                       'new':['app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py','tests/test_xr_warning_view.py']},
     'unchanged_protected_interfaces':['nativeGUIlayers_empty','all51_source_before','all_wire_versions','all_browser_clients','media_settings','scientific_HMI_behavior'],
     'public_api_proof':['XRSceneView publicconstructor and viewport add/remove','vendor scene.clear/destroy/frame.clear cleanup','vendor sc.Widget/ui.Label text/color example','vendor XRPrimPathTransformBasis example'],
     'runtime_unproved':['native_generated_UI_rootlayer_immutability_and_cleanup','decoded_warning_pixels_in_both_views','HUD_pose_readability'],
     'capture_payload_or_proof_accessed':False,'new_error_policy':'Report/proposal/stop; no automatic16'}
obs_path=out/'native-warning-view-observations.json';obs_path.write_text(json.dumps(obs,indent=2)+'\n',encoding='utf-8')
manifest=root/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 7. Research / Solution Design');end=before.index(b'## 8. Orchestrator design decision',start)
addition=('### Cycle15 exact compatible native bright warning renderer: final design\n\n'
          'Owner accepts brighttext nearHUD and authorizes missingwarningintegration/focusedcheck within15. '
          'Official shippedSDKregistry resolves shortversion110.3/v2; exactxr1.0.4+00c488ae.wx64.r.cp312 '
          'metadata/565783bytearchive acquired and staticallyinspected, archiveSHA256 '
          'c9e8e498e50e230a7de00ecdc724f30085ebdbaefaf18a67e59cbe956d5d8445. Initial404s were wrong '
          'registry-version/prefix paths, not packageabsence. No packageinstalled/loaded/native launch. '
          'Vendor exacttests establish directXRSceneView create/add, sc.Widget/ui.Label text/color, '
          'XRPrimPathTransformBasis and clear/destroy/frameclear/remove cleanup. No xr_utils required.\n\n'
          'Recommend native-only passive mirror of executedWindow.visible/Label.text through additiveHMI '
          'andStudyService publicreadonlyseam; sameownerpostupdate, approvedDriverCamera basis, transparent '
          'brightyellow text nearHUD, no newtimer/decider/service/protocol/JSwarning orGUIlayers change. '
          'Exactscope5modified/2new documented; corefilesoutside51 require Rootadditiveauthority receipt. '
          'Source51 remains exact; no productionedit. Runtime generatedUIcleanup/rootlayerimmutability '
          'and actualdecodedwarningbothviews remain freshfocusedQA gates, no pixelproof inferred from '
          'executionflags/packageexamples. RECOMMEND_DESIGN_REVIEW, no staticAPIblocker remains. '
          'research/repair_15/native_warning_view_design.md SHA256 '+digest(report)+'; '
          'native-warning-view-observations.json SHA256 '+digest(obs_path)+'. No wholeQA repeat or '
          'unexecutedTask7gate waiver; newindependenterror report/stop/no automatic16.\n\n').encode('utf-8')
if manifest.read_bytes()!=before:raise RuntimeError('Manifest changed; reread before append')
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
receipt={'report_sha256':digest(report),'observations_sha256':digest(obs_path),'manifest_before_sha256':sha(before),'manifest_after_sha256':sha(after),
         'prefix_before_section7_unchanged':after[:start]==before[:start],'sections8_onward_unchanged':after[after.index(b'## 8. Orchestrator design decision',start):]==before[end:],
         'source_count':51,'source_differences':diff}
(out/'native-section7-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
