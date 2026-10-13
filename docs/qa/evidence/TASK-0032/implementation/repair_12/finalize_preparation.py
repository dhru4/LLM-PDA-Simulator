"""Seal completed offline work and append only the Implementation manifest section."""
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[5]
sys.path.insert(0,str(HERE))
import control_supervisor as helper

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2)+'\n' if not isinstance(value,str) else value)

helper.preservation()
production=HERE/'production'
comparison=json.loads((production/'comparison.json').read_text(encoding='utf-8'))
assert comparison['all_exits_zero'] and comparison['unaffected49_unchanged']
files=json.loads((production/'checkpoint-after.json').read_text(encoding='utf-8'))['files']
changed={name:files[name] for name in comparison['changed_paths']}
recipe=dict(disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED',cycle=12,maximum_kit_launches=1,maximum_node_launches=1,
    command=[sys.executable,str(HERE/'control_supervisor.py')],
    source_checkpoint_sha256=sha(production/'checkpoint-after.json'),
    native_command='tools.launch_xr_interface.build_command(KIT) plus fixed --/log/file=<unique run>/kit.log and --exec control_native.py',
    approved_launch_pattern='Existing tools.launch_xr_interface.verify/load_config/build_child_environment and launch_kit1103.prepare_profile; no launcher.main, HTTPS server, browser or media proxy',
    kit_root=str(helper.KIT),run_directory=str(helper.RUN),private_directory=str(helper.OWN_PRIVATE),
    unique_paths_must_be_absent=True,private_acl='Read parent and inherited child ACL; only current user/SYSTEM/Administrators allowed, inheritable full current-user access; no Set-Acl',
    certificate=str(helper.PRIVATE/'xr-demo.test.pem'),ca=str(helper.PRIVATE/'ca/rootCA.pem'),
    control_config='New absolute-expiry <=900s random grant, readonly status/catalog permissions, protocol4; persistent CA/cert/key unchanged',
    unused_config_field='Strict interface config requires random enrollment_proof field; no proof file, bootstrap, cookie, browser proof operation or enrollment request',
    node_calls=['InterfaceClient.connect()','InterfaceClient.refresh({renew:false})',"InterfaceClient.request('catalog',{cursor:0})"],
    tls='NODE_EXTRA_CA_CERTS set before Node spawn; exact https://localhost:19444 Origin, v4 subprotocol, rejectUnauthorized=true, perMessageDeflate=false; child debug/TLS override variables removed',
    native_seconds=240,node_seconds=15,readiness_seconds=30,control_observation_seconds=25,render_barrier_seconds=30,
    production_timeouts_unchanged='2s queued read / 3s client / 30s idle receive / 5s owned media stop barrier',
    profiling=dict(api='sys.setprofile/getprofile',thread='native owner only',precondition='None',restored='finally before teardown',
       functions=['GatewayOwner.update','Dispatcher.update','Host.observe','LifecyclePipeline.update'],
       maximum_records=128,maximum_nesting=8,maximum_milliseconds=60000,frames_or_arguments_retained=False),
    results=dict(native_max_bytes=32768,client_max_bytes=4096,requests_maximum=3,
       safe_status_fields=['reason','connected','ready','scenarioLoaded'],identifiers_or_labels=False,
       independent_outcomes=['native_execution_passed','control_passed','shutdown_passed','inventory_complete','process_exit','owned_cleanup_complete']),
    admission='same EMPTY/IDLE service; 17 healthy owned settings, cloudxr-webrtc and current-process 49100 listener; approved stage only',
    cleanup='Restore profiler; dispose client; normal participant shutdown; verify released media/gateway/audit and original runtime; public context render barrier; close unsaved diagnostic stage; quit. Direct Popen exit retained. Reuse supervisor_v4 monitor and exact identity-bound held-handle PowerShell7 child cleanup. UNKNOWN metadata remains UNKNOWN. Delete only two owned ephemeral config files and exact private directory.',
    preservation='51 source hashes, QA11 96 files, prior v2/v3/v4 seals, persistent credential fingerprints and global runtime manifest/DLL before/after',
    forbidden=['lifecycle mutations','browser/native acceptance claim','automatic retry','second diagnostic launch','runtime/trust/security changes','vendor changes'],
    current_execution='No native launch, grant generation, private config creation or profile preparation performed during this preparation.')
save(HERE/'control-recipe.json',recipe)
pins=[HERE/name for name in ('control_profile.py','control_client.mjs','control_native.py','control_supervisor.py','test_control_profile.py','test_control_client.mjs','control-recipe.json','control-python-tests-final.log','control-node-tests-final.log')]
pins += [production/'checkpoint-after.json',HERE.parent/'repair_11/supervisor_v4.py',HERE.parent/'repair_11/run_probe_v2.py']
pins += [ROOT/name for name in ('tools/launch_xr_interface.py','tools/launch_kit1103.py','extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py','scenes/highway_v4_physics.usda','apps/kit1103/llmpda.sim.xr.kit')]
pins += [Path(sys.executable),Path(helper.NODE),Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js')]
frozen={str(path.relative_to(ROOT)).replace('\\','/') if path.is_relative_to(ROOT) else str(path).replace('\\','/'):sha(path) for path in pins}
save(HERE/'control-freeze.json',dict(disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED',files=frozen))
report='''# Cycle12 implementation and diagnostic preparation

Production shutdown correction is READY_FOR_PRE_QA. The native control diagnostic is separately ROOT_REVIEW_REQUIRED_NOT_EXECUTED. No native/browser launch, grant generation, private configuration creation or profile preparation occurred. Control cause remains UNKNOWN; no control timing/deadline/transport behavior was changed.

The stable operational record owns the existing media/gateway resources independently of the IExt dictionary. Deferred completion and subscription closures retain stable facts rather than the cleared IExt instance. Only the same claimant, successful gateway shutdown and media result exactly True release the guard. False/truthy values, exception, cancellation, failed startup/no media and gateway failure retain resources and quarantine. Four new focused cases cover dictionary clear, failure retention, different claimant and duplicate completion/re-enable. Public 6/5/10 schemas stay exact.

Validation: 22 focused composition tests; 507 full Python tests; 44 existing JavaScript tests; validate_project; validate_usd_paths on the approved scene; build_extension. All six command exits were 0. Full Python ran 56.469 seconds. Source bytes were identical before/after validation; exactly the two approved paths changed and other49 remain exact. All raw logs, diff and comparison are retained under production/.

The compact diagnostic uses production InterfaceClient and the accepted installed ws adapter: one connection, at most hello/status/catalog, verified CA/hostname/Origin, no retries or mutations. Validated status projection is only reason/connected/ready/scenarioLoaded. A public owner-thread profiler records at most128 timings for four hash-pinned repository functions, nesting8, no frames/args/results retained, and finally restores the original None profiler. No growing observation file is written during that phase.

Preparation tests: 6 Python and 5 Node cases pass (exit0), covering actual public profiling, preservation/restoration on exception, nesting/time bounds, redaction, held-handle identity checks, private ACL validation, exactly three ordered reads, first-error stop/disposal, strict status schema, bounds and safe code projection. Initial 5+5 passing logs are also retained. Existing logger.status() supplies sample_count and service.trial_status() contains it under logger; this is read-only. Parent/child private ACLs are validated without Set-Acl; only owned ephemeral files are removed. Previously failing PowerShell5 cleanup is not reused: the successful held-handle pattern runs with PowerShell7, checks PID/creation/executable/hash before Kill, and keeps incomplete inventory explicit. Existing supervisor_v4 monitor/identity primitives are reused without modifying sealed evidence.

Native execution, client control result, shutdown, inventory completeness and process exit are separate facts in acquisition-summary.json. A native success cannot imply control success or runtime acceptance. Public scene/render/shutdown behavior remains subject to actual observation. The recipe preserves the existing approved launcher verify/profile preparation pattern; no HTTPS server/main/browser starts. The strict interface configuration requires an unused random enrollment_proof field, but no proof file or browser enrollment operation is performed. Root reviews exact scripts and recipe before any launch.

Source checkpoint SHA256: CHECKPOINT
Diagnostic freeze SHA256: FREEZE
Recipe SHA256: RECIPE

Only approved production changes (bytes/SHA256):
CHANGED
'''
report=report.replace('CHECKPOINT',sha(production/'checkpoint-after.json')).replace('FREEZE',sha(HERE/'control-freeze.json')).replace('RECIPE',sha(HERE/'control-recipe.json')).replace('CHANGED',json.dumps(changed,indent=2))
save(HERE/'report.md',report)
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
if not manifest.exists():
    candidates=list((ROOT/'docs/tasks/active').glob('TASK-0032*'));assert len(candidates)==1;manifest=candidates[0]
raw=manifest.read_bytes();marker=b'## 10. QA record';assert raw.count(marker)==1
addition=('\n### Cycle12 stable shutdown implementation and control diagnostic preparation\n\n'
  'READY_FOR_PRE_QA for the approved two-file shutdown correction; diagnostic separately READY_FOR_ROOT_REVIEW_NOT_EXECUTED. '
  'Stable ownership survives IExt dictionary clearing, exact True/same claimant/gateway-success release; failure retains quarantine/resources. '
  '22 focused / 507 Python / 44 JS tests and all four required checks pass, every command exit0. '
  'Source51 checkpoint '+sha(production/'checkpoint-after.json')+'; exactly extension.py and composition tests changed, other49 exact. '
  'Prior QA11 and diagnostic seals preserved. Helper offline checks6 Python+5 Node pass. '
  'One native+Node read-only recipe prepared; no native launch/credentials/profile preparation. '
  'Control cause UNKNOWN; separate native/control/cleanup/inventory results, validated safe reason/flags only, public bounded timing, inherited ACL validation and identity-scoped cleanup. '
  'Recipe '+sha(HERE/'control-recipe.json')+'; freeze '+sha(HERE/'control-freeze.json')+'. '
  'Evidence: docs/qa/evidence/TASK-0032/implementation/repair_12/report.md, production/{results.json,scoped.diff,checkpoint-after.json}, control-freeze.json. '
  'Root review required before the one diagnostic execution; no independent QA or acceptance claim.\n\n').encode()
assert b'### Cycle12 stable shutdown implementation and control diagnostic preparation' not in raw
manifest.write_bytes(raw.replace(marker,addition+marker,1))
save(HERE/'manifest-append.json',dict(before_sha256=hashlib.sha256(raw).hexdigest(),after_sha256=sha(manifest),only_section9_append=True))
helper.preservation()
seal={str(path.relative_to(ROOT)).replace('\\','/'):sha(path) for path in HERE.rglob('*') if path.is_file() and '__pycache__' not in path.parts and path.name!='sealed_hashes.json'}
save(HERE/'sealed_hashes.json',seal)
print(json.dumps(dict(checkpoint=sha(production/'checkpoint-after.json'),recipe=sha(HERE/'control-recipe.json'),freeze=sha(HERE/'control-freeze.json'),seal=sha(HERE/'sealed_hashes.json'),changed=changed),indent=2))
