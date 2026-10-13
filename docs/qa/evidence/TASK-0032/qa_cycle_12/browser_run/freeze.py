import ast,json
from prepare import ROOT,OUT,sha,save,current_dependencies,old
approved=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_12/browser_helper_v2'
pins={'native_observer.py':'8f44576ee8c34b2e82703e7a0ff1c8a5c253a663057c2ce48d16ba4e4785d31a','observation.py':'e463593a4837e112a8a7eb1f8c9870e9ff407c757695656e8a2abb50119f4a07','freeze.json':'29b2342c9636fa9df563052dadf451abcf0faeb900e75465887d772589cd7a3d','recipe.json':'cb8a1c368cc9cc5deb01b01f2105be21adb41b6e81b4071f9ff8b92b2b9d0579'}
assert all(sha(approved/n)==h for n,h in pins.items())
assert all(sha(OUT/n)==pins[n] for n in ('native_observer.py','observation.py'))
seal=OUT.parent/'offline_sealed_hashes.json'
assert sha(seal)=='005a9bbee3e6aecd9ff3a9ae7c4953ef3f00171b14f9cb50ae144920bba70546'
sealed=json.loads(seal.read_text());assert all(sha(OUT.parent/p)==h for p,h in sealed.items())
assert sha(OUT.parent/'phase_checkpoint_offline_ready.json')=='00e44dc7f6025a362ce8cec965d3260a7e33d7bc1286d05526f64396f46339ad'
for p in OUT.glob('*.py'):ast.parse(p.read_text())
source=old.snapshot();assert not source['mismatches'];save('source_preflight.json',source)
helpers={p.name:sha(p) for p in OUT.iterdir() if p.suffix in ('.py','.ps1')}
save('recipe_frozen.json',{'approved_pins':pins,'helpers':helpers,'offline_seal_verified':len(sealed),'helper_delta':['prepare imports current QA12 utility','native_observer and observation copied byte exact from Root-approved v2','launch and cleanup unchanged QA11'],'recipe':json.loads((approved/'recipe.json').read_text()),'launch_authorized_by_root':True,'no_secret_capture':True})
save('dependencies_preflight.json',current_dependencies())
print(json.dumps({'pins_verified':True,'offline_files_verified':len(sealed),'source_mismatches':source['mismatches'],'helpers_frozen':len(helpers)}))
