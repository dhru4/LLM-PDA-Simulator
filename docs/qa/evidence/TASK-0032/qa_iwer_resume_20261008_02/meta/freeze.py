import ast,json,sys
from prepare import ROOT,OUT,sha,save,current_dependencies,old
previous=OUT.parents[1]/'qa_cycle_4_resume_20261008_02/meta'
helpers={p.name:{'sha256':sha(p),'prior_sha256':sha(previous/p.name) if (previous/p.name).exists() else None} for p in OUT.glob('*.py')}
for p in OUT.glob('*.py'):ast.parse(p.read_text())
assert helpers['native_observer.py']['sha256']==helpers['native_observer.py']['prior_sha256']
assert helpers['launch.py']['sha256']==helpers['launch.py']['prior_sha256']
inputs={p:h for p,h in [('docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json','4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2'),('conditions/fixed_visual_only.json','6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94'),('conditions/no_warning_control.json','69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089')]}
assert all(sha(ROOT/p)==h for p,h in inputs.items())
save('recipe_frozen.json',{'helpers':helpers,'inputs':inputs,'only_copied_recipe_change':'prepare.py imports new QA5 source utility; native observer and parent launch unchanged','diagnostic':'console.info XRView failure, fixed five-field record, bootstrap development opt-in only','route':'/participant/?dev=iwer explicit desktop emulation; native Meta separate tier','no_secret_capture':True})
current=current_dependencies();save('dependencies_preflight.json',current)
prior=json.loads((previous/'dependency_after.json').read_text());drift={p:{'previous':h,'current':current['files'].get(p)} for p,h in prior['files'].items() if current['files'].get(p)!=h}
save('runtime_comparison.json',{'drift':drift,'profile_exclusions':[],'old_pass_not_relabelled':'Fresh public stage/frame/service health required on bounded browser run; old scientific observations preserved, no broad trial rerun.'})
print(json.dumps({'helpers_frozen':len(helpers),'input_count':len(inputs),'dependency_drift':drift}))
