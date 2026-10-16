import hashlib,importlib.util,json,difflib,ast
from pathlib import Path
N=Path(__file__).resolve().parent;OLD=N.with_name('native_meta_audio_helper_v4');R=N.parents[5]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
for n in ('supervisor.py','bootstrap.py','preflight.py','package_manifest.json','qualification.mjs'):assert sha(N/n)==sha(OLD/n)
for p in N.glob('*.py'):ast.parse(p.read_text())
spec=importlib.util.spec_from_file_location('qa_v5_preparation',N/'supervisor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
source=m.source_facts();profile=m.safe_profile_snapshot()
assert profile['raw_sha256']=='e0cc65e0f770b44d611782d8035066957e0fc49c47b4946314ca393d10b9abcb'
assert all(not v['present'] and v['valid_type'] for v in profile['allowlisted_settings'].values())
r=read(OLD/'recipe.json');r.update(schema='task32_native_meta_text_audio_recipe_v5',status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',current_profile=profile,
 proposed_output='D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/qa_cycle_17_meta_text_audio_v5',preparation_scope='Owner objective waveform/playback-initiation acceptance replaces listening; native graphics/source/science unchanged')
r['static_read_pins'].update({
 'docs/qa/evidence/TASK-0032/research/native_audio_production_witness_20261010.md':'f05ad543cdf5a9c3a8bcd4d8f57df052e3776d9e58c3fd5d630f7b9a6e25f18d',
 'docs/qa/evidence/TASK-0032/orchestrator/owner_audio_production_acceptance_20261010.json':'4f9d1621bfee885f18bd0e374aa22256642ddf26b9fc49ed4e7b6897437d3a59',
 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/DLLs/winsound.pyd':'a1f2e6f0a1bc78b674f6f780bd36224f7b243b8fd09b5a5a1732bdf5352ad02b',
 'extension/llm_pda.simulator/llm_pda_simulator/paths.py':'61d7c6034378255a32695ac05a0dd175cde8228225f62f544690408831877c84'})
for name,h in r['static_read_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
r['launch']['argv_template']=[x.replace('<FROZEN_V4>','<FROZEN_V5>') for x in r['launch']['argv_template']]
r['public_sequence'][3]='After actual current native cockpit pixels and usable capture timing qualify, one QA Node readyAndCapture call atomically writes run-bound capture_ready.json and immediately captures. Native helper checks visual qualification/freshness/same service/native health, then one service.run; no listening or human readiness fields.'
r['public_sequence'][4]='Real TOR3s/frozen fixed_visual_audio plan, actual auditory_tone true and unchanged builtin winsound.pyd/HMI source; bounded controlled valid nonzero WAV before/atTOR/after with source/creation truth. Actual positive full native warning text pixels and natural completion/hidden/clear; no replay.'
r['bounds'].pop('operator_ready_seconds_max',None);r['bounds'].pop('operator_ready_freshness_seconds',None);r['bounds'].pop('operator_listening_reply_seconds_max',None)
r['bounds'].update(capture_ready_wait_seconds_max=180,capture_qualification_freshness_seconds=120)
r['capture']['readiness']='QA actual cockpit/highway visual qualification and deliberate once-only capture_ready handoff; exact current run/native request/timing, finite nonfuture age0..120s and observed after current request. No operator readiness/listening/heard fields.'
r['capture']['sequence']='qualification1 and optional2; verified current native preview qualification -> readyAndCapture; one later clear capture'
r['audio_witness']={'authority':'docs/qa/evidence/TASK-0032/orchestrator/owner_audio_production_acceptance_20261010.json',
 'label':'GENERATED_WAVEFORM_AND_WINDOWS_PLAYBACK_INITIATED','backend':'Real original pinned hmi.py -> real builtin winsound.PlaySound; no monkeypatch/hook/new backend or extra playback call',
 'waveform':'Trusted HMI_DIR/tone_1000Hz_500ms_100pct.wav; read at most128KiB+1 bound byte, RIFF/WAVE monoPCM16/44100Hz/22050frames/exact44100data bytes/nonzero signed PCM; before/atTOR/after SHA and preexisting-vs-created truth; never write/overwrite',
 'correlation':'Actual event diagnostic_early_tor and logger TOR3.0, HMI recordtime3.0, exact executed frozen plan/condition/audio parameters, auditory_tone is True (not presented/intent only), nativeXR atwarning and finalizedlogs',
 'not_measured':['endpoint output','acoustic signal','audibility','volume','completed500ms playback','Meta-decoded or physical-headset audio'],
 'unchanged':'fixed_visual_audio/earlyTOR input, HMI sound/volume/device configuration, stop/reset through existing public lifecycle only'}
r['acceptance_limits']=['No CloudXR audio or tactile requirement','Objective waveform and Windows playback initiation only; no endpoint/audibility/completion/Meta-decoded audio claim','Actual native pixel qualification then full text/clear in identified displayed view(s); inactive frontend capture alone is insufficient','No trial replay or scientific/input/production change','Remaining Task7 browser/native/security/confidence gates stay incomplete until independently proved']
r['static_risks']=[v for v in r['static_risks'] if 'Operator' not in v and 'Operator' not in v.title() and 'operator' not in v.lower()]
r['safe_sample_fields']=[v for v in r['safe_sample_fields'] if 'operator' not in v.lower()]
r['tests']={'python_focused':15,'log':'helper_tests.log','capture_ready_invalid_cases':8,'valid_fake_capture_frames':21,'capture_log':'capture_ready_test.log','provenance':'QA-only fixtures; real winsound import/pyd inspection without PlaySound; no native output claim','qualification_driver':'Byte-exact v4, 11 prior fake fixtures plus sealed inactive capability100ms proof; actual native qualification remains required','production_suites':'Unchanged source54 and existing exact517Python53JS checkpoints; not repeated'}
save('recipe.json',r)
save('preparation_verification.json',{'source54_exact':True,'current_profile':profile,'static_pins':len(r['static_read_pins']),'runtime_executed':False,'playback_calls_by_QA':0,'native_graphics_files_unchanged':True,'prior_v4_freeze':sha(OLD/'freeze.json'),'inactive_capture_seal':sha(R/'docs/qa/evidence/TASK-0032/qa_cycle_17_meta_capture_preflight_v4/sealed_hashes.json')})
(N/'scoped.diff').write_text(''.join(''.join(difflib.unified_diff((OLD/n).read_text().splitlines(True),(N/n).read_text().splitlines(True),fromfile='v4/'+n,tofile='v5/'+n)) for n in ('native_audio.py','capture.mjs','recipe.json')),encoding='utf-8')
files=['native_audio.py','audio_witness.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json','capture.mjs','qualification.mjs','recipe.json','test_readiness.py','test_composition.py','test_audio_witness.py','test_capture_ready.mjs','helper_tests.log','capture_ready_test.log','preparation_verification.json','scoped.diff']
save('freeze.json',{'schema':'task32_native_meta_text_audio_helper_v5_freeze','files':{p:sha(N/p) for p in files},'runtime_authorized':False})
print(json.dumps({'freeze':sha(N/'freeze.json'),'recipe':sha(N/'recipe.json'),'files':len(files),'profile':profile['raw_sha256']}))
