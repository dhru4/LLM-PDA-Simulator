import ast,json
from prepare import ROOT,OUT,sha,save,current_dependencies,old
approved=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_13/browser_helper_v3'
pins=json.loads((OUT.parent/'helper_pins.json').read_text())['root_supplied']
assert all(sha(approved/n)==h for n,h in pins.items())
assert all(sha(OUT/n)==pins[n] for n in ('native_observer.py','observation.py'))
assert json.loads((OUT.parent/'offline_ready.json').read_text())['helper_tests_fresh']==14
for p in OUT.glob('*.py'):ast.parse(p.read_text())
helpers={p.name:sha(p) for p in OUT.iterdir() if p.suffix in ('.py','.ps1')}
save('recipe_frozen.json',{'approved_pins':pins,'helpers':helpers,'recipe':json.loads((approved/'recipe.json').read_text()),'helper_delta':['prepare imports QA13 source utility','native/observation copied exact approved v3','parentlaunch and cleanup unchanged QA12'],'actual_quality_before_interaction':True,'no_secret_capture':True})
current=current_dependencies();save('dependencies_preflight.json',current)
prior=json.loads((OUT.parents[1]/'qa_cycle_12/browser_run/dependency_after.json').read_text())
save('runtime_comparison.json',{'drift':{p:{'previous':h,'current':current['files'].get(p)} for p,h in prior['files'].items() if current['files'].get(p)!=h},'profile_exclusions':[],'runtime_reuse':False,'reason':'Fresh native lifecycle/local-monitoring actual-stream quality required; no offline repeat'})
print(json.dumps({'frozen':True,'credentials_created':False,'helper_count':len(helpers)}))
