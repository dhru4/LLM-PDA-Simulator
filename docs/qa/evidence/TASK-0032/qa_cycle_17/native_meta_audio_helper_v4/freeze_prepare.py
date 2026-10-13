import hashlib,importlib.util,json,difflib
from pathlib import Path
N=Path(__file__).resolve().parent;OLD=N.with_name('native_meta_audio_helper_v3');R=N.parents[5]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
for n in ('native_audio.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json','test_readiness.py','test_composition.py'):assert sha(N/n)==sha(OLD/n)
spec=importlib.util.spec_from_file_location('qa_v4_supervisor_preparation',N/'supervisor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
source=m.source_facts();profile=m.safe_profile_snapshot()
assert profile['raw_sha256']=='e0cc65e0f770b44d611782d8035066957e0fc49c47b4946314ca393d10b9abcb'
assert all(not v['present'] and v['valid_type'] for v in profile['allowlisted_settings'].values())
r=read(OLD/'recipe.json');r.update(schema='task32_native_meta_text_audio_recipe_v4',status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',current_profile=profile,
 proposed_output='D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/qa_cycle_17_meta_text_audio_v4',preparation_scope='Capture-only focus/identity/freshness correction; native helper/package/source unchanged')
r['static_read_pins']['docs/qa/evidence/TASK-0032/research/native_meta_capture_recovery_20261010.md']='d163950e02f17028ac48bd7d7a588bca0985fda9e45bcc169077fbde276a6d62'
skill='C:/Users/Dhru/.codex/plugins/cache/openai-bundled/computer-use/26.1007.21434/'
for p,h in [('skills/computer-use/SKILL.md','8211e4b11a19a0dc4f0ace91096c74c5b36037ca4cb2c8988f0f535bb209e951'),('docs/guidance.md','b171b26bc19f49226bb594bf3ed3f36666e5dd063a996c297986b2b461ac8efd'),('docs/api.md','c36d005fb98ed79837a1a5d4605ebad036cec95864e5646f451425163d5c16af')]:r['static_read_pins'][skill+p]=h
for name,h in r['static_read_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
r['launch']['argv_template']=[x.replace('<FROZEN_V3>','<FROZEN_V4>') for x in r['launch']['argv_template']]
r['capture'].update(qualification_module='qualification.mjs',qualification_max_ms=60000,qualification_max_attempts=2,qualification_capture_max_ms=12000,
 qualification='After actual nativeReady: createQualification -> attempt: list_windows unique exact returned Meta app/title, get_window, activate_window, immediate state capture and retain actual state.window. Inspect native pixels; one documented fresh recovery maximum. Fast timing alone does not prove target pixels. No START if timing/pixels fail.',
 deadline_limit='No documented cancel. Overrun detected on return; no further action/START after qualification60s or trial12s bound. No hard cancel guarantee.',
 readiness='Genuine fresh user native-view/listening receipt + visually verified current qualification; readyAndCapture independently reads exact usable timing receipt and rejects wrong window or unqualified timing before writing readiness.',
 inactive_preflight='Optional separate Root-admitted capture-only output; proves focus/target/speed only, never substitutes actual post-nativeReady cockpit qualification')
r['public_sequence'][2]=r['capture']['qualification']
r['tests']={'new_fake_sky_cases':11,'log':'qualification_tests.log','provenance':'Controlled clock/fake Sky only; no native/target pixel claim','unchanged_native_helper_tests':'9 prior focused fixtures reused by byte-exact native_audio/test files from v3','unchanged_burst_tests':'v3 capture_test_02 passed21 targets/10.014s plus prewrite byte and finite-time cases; changed capture state-window retention/current qualified-timing guard covered by new fixtures','no_production_tests_repeated':True}
save('recipe.json',r)
oldseal=R/'docs/qa/evidence/TASK-0032/qa_cycle_17_meta_text_audio_v3/sealed_hashes.json';assert sha(oldseal)=='b58aaf149e902a28158f59b187c86afcdc44e58d0c49e629457599b10ecc2cca'
for p,h in read(oldseal).items():assert sha(oldseal.parent/p)==h
save('preparation_verification.json',{'source54_exact':True,'current_profile':profile,'static_pins':len(r['static_read_pins']),'prior_v3_sealed33_exact':True,'runtime_executed':False,'unchanged_native_files':[n for n in ('native_audio.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json')],'prior_v3_test_logs':{n:sha(OLD/n) for n in ('helper_tests.log','capture_test_02.log')}})
(N/'capture.diff').write_text(''.join(difflib.unified_diff((OLD/'capture.mjs').read_text().splitlines(True),(N/'capture.mjs').read_text().splitlines(True),fromfile='v3/capture.mjs',tofile='v4/capture.mjs')),encoding='utf-8')
files=['native_audio.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json','capture.mjs','qualification.mjs','recipe.json','test_readiness.py','test_composition.py','test_qualification.mjs','qualification_tests.log','preparation_verification.json','capture.diff']
save('freeze.json',{'schema':'task32_native_meta_text_audio_helper_v4_freeze','files':{p:sha(N/p) for p in files},'runtime_authorized':False})
print(json.dumps({'freeze':sha(N/'freeze.json'),'recipe':sha(N/'recipe.json'),'capture':sha(N/'capture.mjs'),'qualification':sha(N/'qualification.mjs'),'files':len(files),'profile':profile['raw_sha256']}))
