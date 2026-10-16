"""Root read-only verification and one exact zero-trial stopped-profile-loss runtime admission."""
import hashlib, importlib.util, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
E = ROOT / 'docs/qa/evidence/TASK-0032'
H = E / 'qa_cycle_18/remaining_nonreconnect_v1'
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

assert sha(H/'freeze.json') == 'e4f7f0c3e494b54d42db683c4e7db46b8c8490a03e689655ce1e07cd6abbfa14'
assert sha(H/'recipe.json') == 'd5db071160f1579fa5f7564c2feca443799469ac04d27f8d169bc57796bb8320'
assert sha(H/'preparation_verification.json') == 'a2a3747288d4564274538ef4a4269385d6db96f0499bcedac656d76021cb5b89'
frozen = read(H/'freeze.json')['files']
assert len(frozen) == 21
for p, digest in frozen.items(): assert sha(H/p) == digest, p
recipe = read(H/'recipe.json')
assert len(recipe['static_pins']) == 86
for p, digest in recipe['static_pins'].items():
    path = Path(p)
    assert sha(path if path.is_absolute() else ROOT/path) == digest, p
package = read(H/'package_manifest.json')
assert len(package['files']) == 42
for p, digest in package['files'].items(): assert sha(Path(package['path'])/p) == digest, p
checkpoint = E/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint) == 'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
files = read(checkpoint)['files']
assert len(files) == 54
for p, facts in files.items(): assert sha(ROOT/p) == facts['sha256'], p
gate = E/'orchestrator/pre_qa_28_placement_batch_ready.json'
assert sha(gate) == 'ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert read(gate)['result'] == 'PRE_QA_READY'
anchor = Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
expected = '5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
warning_expected = '62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert q.sha256_json(read(anchor)) == expected
assert q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json'))) == warning_expected
assert sha(E/'qa_cycle_17/source_expectations_v17.py') == 'f76eb5a035c5d0bfedfe24c58939507d6d1831e2507d2d7393288b00830a1b13'
source = load('root_reentry_source', E/'qa_cycle_17/source_expectations_v17.py')
assert not source.preservation()['failures']
profile = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile) == '1dc5658208cfe5d425c2c56daad81e35117d5527b4e732a6bcea8b4f819e7f51'
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json') == '7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
sys.path.insert(0, str(H))
preflight = load('root_reentry_preflight', H/'preflight.py')
profile_facts = preflight.profile_snapshot(profile)
assert profile_facts == recipe['profile_facts']
sealed_count = 0
seal_receipts = []
for seal in sorted(E.rglob('*sealed_hashes.json')):
    entries = read(seal)
    for p, digest in entries.items():
        path = ROOT/p if p.replace('\\', '/').startswith('docs/qa/evidence/') else seal.parent/p
        assert sha(path) == digest, str(path)
    sealed_count += len(entries)
    seal_receipts.append({'path':str(seal.relative_to(ROOT)), 'sha256':sha(seal), 'count':len(entries)})
prior = E/'qa_cycle_17_browser_residual_v1_resume2/sealed_hashes.json'
assert sha(prior) == '54a83e1dd5d5fa0cd5b6931cf3bfe13ed03ef6a819ef6ac6373cc4df44cefd57'
assert len(read(prior)) == 162
assert read(H/'tests.json')['exit_code']==0 and read(H/'tests.json')['tests']==3
assert recipe['bounds']['max_trials'] == 0
output = ROOT/recipe['proposed_output']
assert not output.exists()
admission = {
    'schema':'task32_root_remaining_nonreconnect_admission_v1', 'task':'XR Integration Task7 / TASK-0032',
    'date':'2026-10-10', 'runtime_authorized':True,
    'helper_freeze_sha256':sha(H/'freeze.json'), 'recipe_sha256':sha(H/'recipe.json'),
    'profile_facts':profile_facts, 'source_checkpoint_sha256':sha(checkpoint),
    'pre_qa_ready_sha256':sha(gate), 'original_anchor_canonical_sha256':expected,
    'warning_anchor_canonical_sha256':warning_expected, 'bounds':recipe['bounds'],
    'browser_steps_sha256':sha(H/'browser_steps.md'), 'output':recipe['proposed_output'],
    'scope':['remaining stopped native-profile loss only','final evidence/security/confidence reconciliation with reconnect deferred'],
    'authority':'Latest owner: for now skip reconnect QA and check other remaining Task7 obligations. Same17 counter; defer reentry and repeated generations, preserve knownFAIL, no requirement waiver.',
    'rules':'One EMPTY/stopped live view only: max1Connect/1EnterXR/1 publicXRCore.request_disable_profile. Observe actual BOTH decoded firstview, then nativeinactive and real browser lost-view feedback/input disposal within30s; exact native world fields/journal unchanged. Zero selection/PREPARE/START/RESET/ABORT/trials/EXIT/reconnect/recovery. Supported existing finite sanitized console only; qualify before Connect. Fresh manualenrollment after actual native/package/TLS readiness; no automatic credentialentry/securitybypass. Strict guardedcleanup/naturalnative-parentexit, persistentTLS preserved. Firstnewindependenterror stops/reportproposal; no productionfix or extra lease/retry.',
    'continuation':'Finish only actual stopped profileloss/cleanup and exact eligible savedproof security-confidence reconciliation. Reentry/threegenerations ownerdeferred, oldFAIL unchanged; no unqualified fullTaskPASS/release. No repeatwarning/audio/Meta/desktop/driving checks.',
    'reuse':'Gate28 reused because source54 and frozen obligations unchanged, not correctness PASS. Independently rerun eligibility/fingerprints/provenance before runtime; no passed unrelated test replay. Full installed accepted inventory verified before finite credentials.',
    'independent_review':{'helpers':21,'static_pins':86,'source_files':54,'renderer_files':42,'profiles':2,'sealed_files':sealed_count,'sealed_receipts':seal_receipts,'protected':source.preservation(),'mismatches':0},
    'counter':{'regular_production_repairs':17,'increment':0}, 'full_task_pass':False,
    'git_actions_authorized':False, 'crash_investigation_authorized':False
}
dest = E/'orchestrator/qa18_remaining_nonreconnect_v1_admission.json'
assert not dest.exists()
dest.write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'sealed_files_verified':sealed_count,'runtime_started':False}))
