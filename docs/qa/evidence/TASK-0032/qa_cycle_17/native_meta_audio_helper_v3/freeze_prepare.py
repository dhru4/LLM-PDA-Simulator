"""Freeze QA-only preparation, never launch native runtime."""
import hashlib,importlib.util,json
from pathlib import Path
N=Path(__file__).resolve().parent;R=N.parents[5]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
spec=importlib.util.spec_from_file_location('qa_meta_preparation_supervisor',N/'supervisor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
source=m.source_facts();profile=m.safe_profile_snapshot()
assert len(source)==54
assert profile['raw_sha256']=='18197f7710c270c3739640cbf0239f22123ef5040617d196eda1612fe3fc85f4'
assert all(not v['present'] and v['valid_type'] for v in profile['allowlisted_settings'].values())
r=read(N/'recipe.json')
r.update(schema='task32_native_meta_text_audio_recipe_v3',status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',updated_utc='2026-10-10',
 preparation_scope='QA-only combined native Meta text/audio; public runtime composition, no participant/CloudXR IExt',current_profile=profile,
 proposed_output='D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/qa_cycle_17_meta_text_audio_v3')
pins={
 'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py':'cb279edc46807da82f7acf84469ccda1730d53115668f95ed8fd592940635782',
 'docs/qa/evidence/TASK-0032/research/native_meta_task7_review_20261010.md':'289ef564910a1860aea3f5b41db88e15b8a9de995106fd521fd260560b96804c',
 'logs/xr-task7-warning-dependency-static/omni.kit.scene_view.xr.zip':'c9e8e498e50e230a7de00ecdc724f30085ebdbaefaf18a67e59cbe956d5d8445',
 'logs/xr-task7-warning-dependency-static/v3-1-omni.kit.scene_view.xr.json':'6a7c843bb5a3a3d6d29c94b320cd6fa1609569d10e72ce49dff8942aced5f05f',
 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kernel/py/omni/ext/_impl/_internal.py':'d7496730ef7e6c09d55568f9dd46d025a414cc38bcf22e0bcb6b77cd947724b8',
 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312/omni/kit/xr/core/scripts/xr_class_wrappers/xrinputdevice_class_wrapper.py':'6de0f280e4d66a3e0273992a3b2230c2d3b1d3bead01b9930afe157b0b9d8e4e'}
r['static_read_pins'].update(pins)
for name,h in r['static_read_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
manifest=read(N/'package_manifest.json');assert len(manifest['files'])==42
for p,h in manifest['files'].items():assert sha(Path(manifest['path'])/p)==h
r['renderer']={'manifest_sha256':sha(N/'package_manifest.json'),'files':42,'archive_id':manifest['id'],'runtime_id':manifest['runtime_id'],'folder':manifest['folder'],'peers':'Exact unchanged preflight.py PEERS plus accepted full application provenance validation'}
r['launch']['argv_template']=r['launch']['argv_template'][:-2]+['--ext-folder',manifest['folder'],'--enable','omni.kit.scene_view.xr-1.0.4','--exec','<FROZEN_V3>/bootstrap.py']
r['launch']['entrypoint_status']='bootstrap validates public native runtime, renderer ID/path/42 hashes/ABI/seven peers before native_audio.py; no progress receipt readers until completion marker'
r['public_sequence']=[
 'Accepted Meta launch plus isolated renderer only; sole Meta owner, exact source/fixture/package/runtime admission; original same-context stage/frame/editor service preparation.',
 'Public session/head IntFlag readiness, exact interface camera/context/units. Construct original pinned WarningView under QA owner; one post-update reflection callback, no lifecycle commands or second warning timer.',
 'Fresh returned unique Sky Meta preview, up to two qualification images; explicitly inspect genuine cockpit/highway pixels and label actual view. Wrong window or impractical capture => no START. No Codex capture or browser substitution.',
 'Root obtains genuine current operator native-view/output endpoint/listening-ready reply. QA one Node REPL readyAndCapture call writes exact run receipt atomically then finite paced Sky captures. Native helper verifies current readiness then one service.run only.',
 'Real TOR3s from fixed_visual_audio and unchanged early fixture; native source/view state and actual positive full TAKE OVER NOW pixels; natural completion/hidden/clear and operator heard yes/no/uncertain separately. No replay.',
 'One public reset and clear. Unsubscribe reflection first, WarningView.close; await public Meta stop; same-stage public rendered barrier; finish_close proves USD/Fabric namespace removal, status hidden/unowned, root unchanged.',
 'Public on_shutdown while live, zero subscriptions/shutdown/noerror/activeNone; then manager disable and only manager/global/core observations. Stage close without save; natural exit0/owned resource and source verification required.'
]
r['capture']={'module':'capture.mjs','actual_control':'node_repl @oai/sky only; fresh returned unique Window','max_seconds':12,'max_images':24,'per_image_bytes':4194304,'total_bytes':67108864,'burst_bytes':54525952,'external_reserve_bytes':12582912,'schedule':'21 targets0..10s every500ms; slow calls reduce coverage, no retry/replay; actual host brackets retained','sequence':'qualification1 and optional2; genuine operator readiness -> readyAndCapture; one later clear capture','qualification':'manual observed actual native Meta preview; finite timestamp age0..120s, matching returned app/window; no assumed target from title alone','limits':'Positive full text pixels and explicit native view only; sparse temporal coverage UNKNOWN; no optical latency claim'}
r['tests']={'python_focused':9,'log':'helper_tests.log','fake_capture':'capture_test_02.log','test_provenance':'Offline QA fixtures only, no native/view/audibility acceptance','reused_product_checks':'Current source54 and warning8/composition24 plus517Python53JS checkpoints unchanged; no new production suite run'}
save('recipe.json',r)
save('preparation_verification.json',{'source54_exact':True,'current_profile':profile,'static_pins':len(r['static_read_pins']),'renderer_files':42,'runtime_executed':False,'prior_meta_seal':sha(R/'docs/qa/evidence/TASK-0032/qa_cycle_17_meta_audio/sealed_hashes.json'),'prior_warning_seal':sha(N.parent/'warning_phase_sealed_hashes.json')})
files=['native_audio.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json','capture.mjs','recipe.json','test_readiness.py','test_composition.py','test_capture.mjs','helper_tests.log','capture_test_02.log','lifetime_proof.json','preparation_verification.json']
save('freeze.json',{'schema':'task32_native_meta_text_audio_helper_v3_freeze','files':{p:sha(N/p) for p in files},'runtime_authorized':False})
print(json.dumps({'freeze':sha(N/'freeze.json'),'recipe':sha(N/'recipe.json'),'files':len(files),'profile':profile['raw_sha256']}))
