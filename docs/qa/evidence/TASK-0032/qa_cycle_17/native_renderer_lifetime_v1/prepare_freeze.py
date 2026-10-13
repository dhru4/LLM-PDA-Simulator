import ast,difflib,hashlib,importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;OLD=H.with_name('native_meta_audio_helper_v5');R=H.parents[5];E=H.parents[1]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
supervisor=(OLD/'supervisor.py').read_text()
supervisor=supervisor.replace('"""Prepared native-only supervisor. Do not execute before Root recipe admission."""','"""Zero-trial renderer lifetime supervisor; execute only with exact Root admission."""')
supervisor=supervisor.replace("run_id = 'meta_audio_' + uuid.uuid4().hex","run_id = 'renderer_lifetime_' + uuid.uuid4().hex")
start=supervisor.index("    save('run_input.json',")
end=supervisor.index("    save('source_before.json'",start)
supervisor=supervisor[:start]+"    save('run_input.json', {'run_id': run_id, 'diagnostic': 'VISIBLE_HELD_DROPPED', 'trial_count': 0, 'audio_calls': 0, 'source_commands': 0})\n"+supervisor[end:]
(H/'supervisor.py').write_text(supervisor,encoding='utf-8')
bootstrap=(OLD/'bootstrap.py').read_text().replace("'native_audio.py'","'native_lifetime.py'").replace('native-only QA observer','zero-trial renderer lifetime diagnostic')
(H/'bootstrap.py').write_text(bootstrap,encoding='utf-8')
for p in H.glob('*.py'):ast.parse(p.read_text())
spec=importlib.util.spec_from_file_location('lifetime_supervisor',H/'supervisor.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
assert len(s.source_facts())==54
profile=s.safe_profile_snapshot();assert profile['raw_sha256']=='2d3d502b924c85dbb27019b8ee1139b5c3b2f754be8a2003088c79519e01075c'
assert all(not v['present'] and v['valid_type'] for v in profile['allowlisted_settings'].values())
old=read(OLD/'recipe.json')
pins={p:h for p,h in old['static_read_pins'].items() if not any(x in p for x in ('fixed_visual_audio','early_tor_fixture','native_meta.py','audio_check_design','native_audio_production','audio_production_acceptance','winsound.pyd','computer-use','native_meta_capture'))}
pins['docs/qa/evidence/TASK-0032/research/native_meta_v5_completion_cleanup_review_20261010.md']='1c98df1d79c3936c187c7fd342ecbf76e6402672b065fe79c16481d95344ba56'
renderer=read(H/'package_manifest.json');rp=Path(renderer['path'])
for rel,wanted in [('omni/kit/scene_view/xr/tests/shared.py','51cbfec508e0deab2df0d3feda794352eb321e4e912282365ef87c789d704818'),('omni/kit/scene_view/xr/tests/test_xr_scene_view.py','32e2bcf06b35034e42e8528d54068b8ff09f4a971ca551b4eb72f88589e9b641')]:pins[str((rp/rel).relative_to(R)).replace('\\','/')]=wanted
for name,h in pins.items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
assert len(renderer['files'])==42 and all(sha(rp/p)==h for p,h in renderer['files'].items())
for folder,seal,digest in [('qa_cycle_17_meta_text_audio_v5','sealed_hashes.json','42b8a58c4874b4ee3491e3f8fc0d2567845bbd00a43a61191214de2761d90e38'),('qa_cycle_17','warning_phase_sealed_hashes.json','48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6')]:
 base=E/folder;assert sha(base/seal)==digest
 for name,h in read(base/seal).items():assert sha(base/name)==h,name
recipe={'schema':'task32_native_renderer_lifetime_control_v1','status':'FROZEN_PENDING_ROOT_RUNTIME_ADMISSION','created_utc':'2026-10-10','authority':'Consolidated QA17, regular production16 unchanged; owner QA-investigation exception. Root approved visible direct-control-only preparation, not runtime.',
 'source_checkpoint':str(s.CHECKPOINT.relative_to(R)).replace('\\','/'),'source_checkpoint_sha256':s.CHECKPOINT_SHA,'static_read_pins':pins,'current_profile':profile,
 'parent_python':old['parent_python'],'kit_python':{'path':str(s.KIT/'kit/python/python.exe'),'sha256':sha(s.KIT/'kit/python/python.exe')},
 'launch':old['launch'],'renderer':old['renderer'],'proposed_output':'D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/qa_cycle_17_native_renderer_lifetime_v1',
 'gate':'Gate28 READY118 unchanged; original105 canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and visual13 canonical62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18 remain independently supplied',
 'reuse':'Source54 unchanged; existing8 offline passes remain eligible subject exact runtime/dependency check at launch. Native profile differs; fresh setup required. Proven v5 natural COMPLETE/text/audio and browser warning are not replayed.',
 'bounds':{'supervisor_wall_seconds_after_child_start':600,'native_work_seconds':480,'cleanup_reserve_seconds':120,'held_and_dropped_shared_seconds':30,'held_and_dropped_shared_updates':300,'connection_seconds':30,'preallocation_frame_barrier_seconds':30,'meta_stop_seconds':35,'independent_final_cleanup_barrier_seconds':30},
 'input':{'world':'unchanged scenes/highway_v4_physics.usda','service':'existing editor-owned EMPTY/IDLE with source hidden; never mutate service','diagnostic_geometry':'one unique /LLMPDA_QA_RendererLifetime_UUID namespace, public XRSceneView camera basis and transparent sc.Widget800x160/Label exact TAKE OVER NOW, same approved native text geometry, visible=True; separate developer allocation, no simulated warning/event','commands_prohibited':['prepare_trial','prepare_warning','run/START','reset_trial','abort_trial','HMI','audio','timeline.stop/commit','forcedGC','private_claims','vendor/source changes','screenshots/browser/authentication']},
 'sequence':['Accepted pinned Meta launcher/provenance, exact renderer42/peers; participant/gateway/CloudXR disabled, XR initially inactive. Open unchanged stage, same-context two-frame barrier, existing service EMPTY/IDLE/source hidden.',
 'Public Meta start/session/head valid enum bits/camera/context/units; construct one unique visible direct XRSceneView control on session layer; public frames establish actual own USD or fresh Fabric geometry and unchanged root. No pixel/readiness/audio claim.',
 'Start one shared30s/300-update release budget. Public scene.clear/destroy/frame.clear/remove exactly once. Retain own documented refs for three updates + public two-frame barrier, record HELD. Drop own label/widget/frame/view refs; identical three updates/barrier, record DROPPED and bounded settling only until own namespace absent and weakref expired.',
 'Every observation separately records USD presence/error, fresh Fabric Attach(captured stageID) presence/error, weakref alive without retained dereference, current/captured stageID, same stage, root hash, exact unchanged service state. No strong renderer aliases in callback/operation arrays or receipts.',
 'Regardless of acquisition failure, attempt remaining public releases without repetition, drop own refs, await public Meta stop, independently observe namespace/root/service, public live on_shutdown/status-zero, managed disable/global/core checks, simulator disable/stage close unsaved; natural exit and source/history proof. Diagnostic failure cannot become PASS from later cleanup.'],
 'interpretation':'HELD-present/DROPPED-absent supports retained-wrapper candidate in this renderer control only. Equal outcomes do not establish product correction. Fresh Fabric query is not original captured wrapper/private-claim proof. No production fix authorized.',
 'tests':{'focused_helper_cases':7,'runtime_tests':0,'log':'helper_tests.log','no_production_suites_repeated':True},'full_task_pass':False}
recipe['launch']['argv_template']=[x.replace('<FROZEN_V5>','<FROZEN_LIFETIME_V1>') for x in recipe['launch']['argv_template']]
recipe['launch']['entrypoint_status']='strict unchanged package preflight then zero-trial native_lifetime.py; only read package receipt after completion marker'
save('recipe.json',recipe)
save('preparation_verification.json',{'source54_exact':True,'static_pins':len(pins),'renderer_files':42,'current_profile':profile,'v5_seal90_exact':True,'browser_warning_seal130_exact':True,'runtime_executed':False,'helper_tests':7})
(H/'scoped.diff').write_text(''.join(difflib.unified_diff((OLD/'supervisor.py').read_text().splitlines(True),supervisor.splitlines(True),fromfile='v5/supervisor.py',tofile='lifetime/supervisor.py'))+''.join(difflib.unified_diff((OLD/'bootstrap.py').read_text().splitlines(True),bootstrap.splitlines(True),fromfile='v5/bootstrap.py',tofile='lifetime/bootstrap.py')),encoding='utf-8')
files=['native_lifetime.py','lifetime.py','test_lifetime.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json','recipe.json','helper_tests.log','preparation_verification.json','scoped.diff']
save('freeze.json',{'schema':'task32_native_renderer_lifetime_freeze_v1','files':{name:sha(H/name) for name in files},'runtime_authorized':False})
print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'files':len(files),'static_pins':len(pins),'profile':profile['raw_sha256']}))
