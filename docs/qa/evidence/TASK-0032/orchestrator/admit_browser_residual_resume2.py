"""Owner-authorized single unchanged B1 restart; no crash investigation."""
import argparse, hashlib, json
from pathlib import Path
ROOT = Path('D:/ov/LLM-PDA-Simulator')
BASE = ROOT / 'docs/qa/evidence/TASK-0032'
HERE = BASE / 'qa_cycle_17/browser_residual_v2'
PRIOR = BASE / 'qa_cycle_17_browser_residual_v1_resume1'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
p = argparse.ArgumentParser()
p.add_argument('--previous-seal-sha256', required=True)
args = p.parse_args()
assert sha(HERE/'freeze.json') == 'd9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
assert sha(HERE/'recipe.json') == '975f7db2820794430ed4a586ecf1f687506c5879e52508352feb4d6212502304'
freeze, recipe = read(HERE/'freeze.json'), read(HERE/'recipe.json')
for name, h in freeze['files'].items(): assert sha(HERE/name) == h, name
for name, h in recipe['static_pins'].items():
    path = Path(name)
    assert sha(path if path.is_absolute() else ROOT/path) == h, name
assert sha(PRIOR/'sealed_hashes.json') == args.previous_seal_sha256
previous = read(PRIOR/'sealed_hashes.json')
for name, h in previous.items(): assert sha(PRIOR/name) == h, name
old = BASE/'qa_cycle_17_browser_residual_v1'
assert sha(old/'sealed_hashes.json') == '7e4cf0f0c0836b8150bf50f9bbc6e2f2041b0a3c896f68946af7277543d0dfb0'
for name, h in read(old/'sealed_hashes.json').items(): assert sha(old/name) == h, name
checkpoint = BASE/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint) == 'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
for name, facts in read(checkpoint)['files'].items(): assert sha(ROOT/name) == facts['sha256'], name
assert sha(BASE/'orchestrator/pre_qa_28_placement_batch_ready.json') == 'ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
package = read(HERE/'package_manifest.json')
for name, h in package['files'].items(): assert sha(Path(package['path'])/name) == h, name
profile_root = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit')
for app, h in [('llmpda.sim.xr','85fb174bdcd9ebab990dd09e0730b8144126a3a06568603134cb84158283af5b'),('llmpda.sim','7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac')]:
    path = profile_root/app/'0.1/user.config.json'
    assert sha(path) == h
    parsed = read(path)
    for key in ('/app/hydra/renderSettings/saveUsdAttributes','/xr/persistence/enabled','/xr/system/openxr/runtime'):
        value = parsed
        for part in key.strip('/').split('/'): value = value.get(part) if isinstance(value,dict) else None
        assert value is None, key
facts = read(PRIOR/'dependency_after.json')['profile']
assert facts['raw_sha256'] == '85fb174bdcd9ebab990dd09e0730b8144126a3a06568603134cb84158283af5b'
assert facts['settings'] == recipe['profile_facts']['settings']
assert facts['historical_drift'] == 'UNKNOWN' and not facts['native_reuse_valid']
cleanup = read(PRIOR/'final_owned_cleanup.json')
assert not cleanup['owned_or_crash_helpers'] and not cleanup['listeners'] and not cleanup['temporary_D_proof_exists']
assert read(PRIOR/'credentials_cleanup.json')['all_absent']
old_admission = BASE/'orchestrator/qa17_browser_residual_resume1_admission.json'
assert sha(old_admission) == '78562dfe37d8208c2b82083f5248e90aa701045a3d60e99c53ec7ff285cda8e0'
admission = read(old_admission)
admission.update(profile_facts=facts, output='docs/qa/evidence/TASK-0032/qa_cycle_17_browser_residual_v1_resume2', previous_incomplete_seal=args.previous_seal_sha256, owner_resume='Owner explicitly requests one restart without crash investigation. If same failure recurs, immediately stop and report proposed scoped plan, no retry or diagnosis. Unchanged frozen B1 scope, fresh manual enrollment, no production changes or regular-cycle charge.', restart_limit=1, stop_on_same_failure=True, crash_investigation_authorized=False)
admission['independent_review'].update(previous_sealed_files=len(previous), v2_delta='None: immutable16helpers/86pins/source54/Gate28, current profiles equal sealed resume1 after; original58sealed files unchanged')
out = BASE/'orchestrator/qa17_browser_residual_resume2_admission.json'
assert not out.exists() and not (ROOT/admission['output']).exists()
out.write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'ADMITTED','receipt':str(out),'sha256':sha(out),'verified':admission['independent_review']}))
