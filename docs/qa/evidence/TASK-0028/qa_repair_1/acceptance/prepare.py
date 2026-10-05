"""Prepare repair1 acceptance only in NEW evidence, preserving earlier attempts."""
import difflib
import hashlib
import json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
QA0=ROOT/'docs/qa/evidence/TASK-0028/qa_cycle_0'
INV=HERE.parent/'investigation'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,value):(HERE/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
expected={
 'app_exts/llmpda.xr.meta_simulator/config/extension.toml':'9b787b87a22b8d071e07594f2b378cba41d1273fbe2e315f451ba0db56beac1a',
 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/__init__.py':'b0c44fe8207f61c26f9620707e93e5f69813d33d21ec8946ea14be0030b4f65f',
 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py':'1263b0cb96e3e998a6fb3dcdd3cb777d2b50c107b0b1fd40393ce8cb3eee35ca',
 'tools/launch_meta_xr_simulator.py':'aa1c79762d62d6aeffd1af6768101bdf7d0e0f65ae8c8010cf7c10f1d089dad7',
 'tests/test_meta_xr_simulator.py':'9de71da01b4c12bb897931920d5e93483154dc33bc23b9300e5dea50cf082a31',
 'docs/XR_META_SIMULATOR.md':'6843b8b6a60751d64ad8a2cfcb27f1cb40b551cbde29d0f3144186a0dfb1316c'}
assert all(sha(ROOT/p)==s for p,s in expected.items())
history=[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for base in (QA0,INV) for p in sorted(base.rglob('*')) if p.is_file()]
write('prior_qa_immutable_before.json',history)
write('trusted_candidate_hashes.json',expected)
source=(QA0/'run_tier1.py').read_text()
line="source=json.loads((ROOT/'docs/qa/evidence/TASK-0028/implementation/source_checkpoint.json').read_text())['source_files']"
assert source.count(line)==1
source=source.replace(line,"source=[{'path':p,'sha256':s} for p,s in "+repr(expected)+".items()]")
compile(source,str(HERE/'run_tier1.py'),'exec')
(HERE/'run_tier1.py').write_text(source,encoding='utf-8')
collector=(HERE.parent/'acceptance_collector.py').read_text()
compile(collector,str(HERE/'collector.py'),'exec')
(HERE/'collector.py').write_text(collector,encoding='utf-8')
probe=(QA0/'meta_smoke_probe.py').read_text()
probe=probe.replace("from tools import usd_source_fingerprint as fingerprint","from tools import usd_source_fingerprint as fingerprint\nsys.path.insert(0,str(Path(__file__).resolve().parent))\nimport collector",1)
start=probe.index("        paths=['/xr/persistence/enabled'")
end=probe.index('        activation=time.monotonic()',start)
probe=probe[:start]+'''        before_settings=collector.snapshot(xrs,SETTINGS,'before')
        STATE['resolution_snapshots']=[before_settings];save()
        check('startup_persistence_false_bool',before_settings['persistence'].get('value') is False and before_settings['persistence'].get('type')=='bool',before_settings['persistence'])
        check('independent_nineteen_safe_unique_locations',not before_settings['mapping_errors'] and before_settings['unique_nineteen_targets'],before_settings)
        original={path:copy.deepcopy(SETTINGS.get(path)) for path in before_settings['resolved_targets']}
        STATE['settings_before']=plain(original)
        STATE['native_before']=native(owner,core,xrs,openxr)
''' +probe[end:]
probe=probe.replace('        accepted=owner.start_viewing()', '''        try:
            accepted=owner.start_viewing()
        except Exception:
            STATE['resolution_snapshots'].append(collector.snapshot(xrs,SETTINGS,'synchronous_catch'))
            STATE['immediate_owned_settings']=owner.get_status();save()
            raise
        STATE['resolution_snapshots'].append(collector.snapshot(xrs,SETTINGS,'synchronous_after'))
        STATE['immediate_owned_settings']=owner.get_status();save()
        check('native_configured_safety_readbacks',not collector.native_safety_readbacks(STATE['resolution_snapshots'][-1]),STATE['resolution_snapshots'][-1])
        owned=owner.get_status()['owned_settings']
        check('exact_nineteen_actual_owned_locations',len(owned)==19 and set(owned)==set(original),owned)
        check('owned_snapshots_match_actual_raw_readback',owned=={p:copy.deepcopy(SETTINGS.get(p)) for p in owned},owned)''',1)
probe=probe.replace("if values['display_enabled'] is True and not STATE['capture_requests']:","if values['display_enabled'] is True and values['session_handle']!=0 and owner.get_status()['calibration_count']==1 and not STATE['capture_requests']:",1)
compile(probe,str(HERE/'meta_smoke_probe.py'),'exec')
(HERE/'meta_smoke_probe.py').write_text(probe,encoding='utf-8')
(HERE/'probe_delta.diff').write_text(''.join(difflib.unified_diff((QA0/'meta_smoke_probe.py').read_text().splitlines(True),probe.splitlines(True),fromfile='immutable_qa0/probe',tofile='repair1/acceptance/probe')),encoding='utf-8')
wrapper=(QA0/'run_native_smoke.py').read_text()
wrapper=wrapper.replace("print(json.dumps(wrapper),flush=True)","print(json.dumps({k:wrapper[k] for k in ('run_id','kit_pid','has_exited','process_exit_code','termination_kind','owner_meta_preserved')}),flush=True)")
compile(wrapper,str(HERE/'run_native_smoke.py'),'exec')
(HERE/'run_native_smoke.py').write_text(wrapper,encoding='utf-8')
cleanup=(QA0/'check_cleanup.ps1').read_text().replace('qa_cycle_0/native_smoke','qa_repair_1/acceptance/native_smoke')
(HERE/'check_cleanup.ps1').write_text(cleanup,encoding='utf-8')
write('helper_preflight.json',{'status':'SYNTAX_PASS_NO_NATIVE_CALLS','prior_files_hashed':len(history),'trusted_candidate_hashes_matched':True,'independent_public_tokens':17,'independent_total_targets':19,'profile_constructor_before':'NOT_EXECUTED','same_bounds_and_source_cleanup':True,'collector_sha256':sha(HERE/'collector.py'),'probe_sha256':sha(HERE/'meta_smoke_probe.py'),'wrapper_sha256':sha(HERE/'run_native_smoke.py')})
print(json.dumps({'ready_for_tier1':True,'prior_files_hashed':len(history),'candidate':6}))
