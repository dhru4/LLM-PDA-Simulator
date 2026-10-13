import ast,json
from prepare import ROOT,OUT,sha,save,current_dependencies,old
previous=OUT.parents[1]/'qa_cycle_9/browser_run'
helpers={p.name:{'sha256':sha(p),'prior_sha256':sha(previous/p.name) if (previous/p.name).exists() else None} for p in OUT.iterdir() if p.suffix in ('.py','.ps1')}
for p in OUT.glob('*.py'):ast.parse(p.read_text())
assert helpers['native_observer.py']['sha256']!=helpers['native_observer.py']['prior_sha256']
inputs={p:h for p,h in [('docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json','4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2'),('conditions/fixed_visual_only.json','6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94'),('conditions/no_warning_control.json','69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089')]}
assert all(sha(ROOT/p)==h for p,h in inputs.items())
save('recipe_frozen.json',{'helpers':helpers,'inputs':inputs,'helper_delta':['prepare.py imports QA10 final timing-repair candidate utility','native observer requires zero-owned waiting and records public get_media_diagnostics alongside status at all boundaries; exact OPENED stage and validated admission checks','parent launch samples public owned ParticipantServer.get_media_outcomes only, at startup/native readiness/changed bounded outcomes/final shutdown; max32 snapshots, no raw request data'],'native_observer_unchanged':False,'route':'/participant/?dev=iwer before Connect','scope':'One IWER media-first attempt after native readiness; stop first failure. No timed credential or live launch from this freeze.','no_secret_capture':True})
current=current_dependencies();save('dependencies_preflight.json',current)
prior=json.loads((previous/'dependency_after.json').read_text());drift={p:{'previous':h,'current':current['files'].get(p)} for p,h in prior['files'].items() if current['files'].get(p)!=h}
save('runtime_comparison.json',{'drift':drift,'profile_exclusions':[],'reuse_decision':'Fresh bounded current scene/frame/service readiness required for changed host and owned process; old observations retained without broad redundant native trial runs.'})
print(json.dumps({'helpers_frozen':len(helpers),'input_count':len(inputs),'dependency_drift':drift,'credentials_created':False,'live_launch':False}))
