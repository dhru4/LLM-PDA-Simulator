import json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_residuals_v3'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54 and all(sha(R/p)==h for p,h in source.items())
assert sha(H/'freeze.json')=='8b3ecb43b6edc1f7b5cef58c5b5d292c6cfaf023113b2d90470607be7075deda'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
# Use the already reviewed history inventory; do not execute old finalizers.
prior_script=(E/'qa_cycle_17/renderer_census_admit.py').read_text()
history_code=prior_script[prior_script.index('count=0'):prior_script.index('reuse=[]')]
namespace={'read':read,'sha':sha,'E':E,'N':E/'qa_cycle_17'};exec(history_code,namespace);count=namespace['count']
base=E/'qa_cycle_17_native_renderer_census_v3';assert sha(base/'sealed_hashes.json')=='1f8c31566e99048967a76c3b22fa40fe92bbb3e8a45a6de7a6f39c6c03a73a72'
for p,h in read(base/'sealed_hashes.json').items():assert sha(base/p)==h;count+=1
assert count==2795
base=E/'qa_cycle_17_native_residuals_v2';assert sha(base/'sealed_hashes.json')=='63e2b5e52c901ff931909cec0c14070563b4c5b357a883783176bd01c87a464e'
for p,h in read(base/'sealed_hashes.json').items():assert sha(base/p)==h;count+=1
pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');failed=[r for r in checks if not r['passed']];assert len(failed)==1 and failed[0]['name']=='v4_feature_production_client'
client=read(N/'client_feature_v4.json');selected=client['responses'][-1]['response'];assert selected['outcome']=='selected' and selected['status']['selected_id']=='invalid'
identity=read(N/'ownership.json')['identity'];after=read(N/'processes_after.json')
assert not any(p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc'] for p in after)
assert not read(N/'listeners_after.json') and read(N/'credentials_cleanup.json')['removed']
assert read(N/'exit.json')=={'code':1,'natural':True} and read(N/'quit.json')['trial_count']==0
before_meta=[p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe'];assert before_meta==[p for p in after if p['Name'].lower()=='metaxrsimulator.exe']
paths=['extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py','extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py','docs/qa/evidence/TASK-0030/qa_cycle_2/run_native_feature.py']
save('api_contract.json',{'files':{p:sha(R/p) for p in paths},'finding':'Empty scenario dict is normalized with existing defaults before validation. apply_scenario normalizes at line463 then validates467; target_lane outside LANES is rejected by validate_scenario line398 before traffic.apply. Existing immutable Task30 fixture uses copied scenario ego.target_lane PRIVATE_ERROR_CANARY; propose that exact invalid-lane strategy for a nonexecuting rejection case.','observed':selected,'classification':'TEST_ERROR','production_change':False})
save('preservation.json',{'source54_exact':True,'prior_files_exact':count,'protected':pres,'owned_process_absent':True,'listeners':[],'preexisting_meta_unchanged':True,'credentials_removed':True,'exit':read(N/'exit.json'),'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json'),'other_profile_drift':'UNKNOWN','exclusions':[]})
outcome={'result':'FAIL','scope':'N1 v3 native residual attempt only; Task7 remains incomplete','classification':'TEST_ERROR','first_failure':failed[0],'client_error':client['error'],'actual_select':selected,'native_pass':sum(r['passed'] for r in checks),'native_fail':1,'trial_count':0,'executed':'Desktop app, approved scene/render barrier, same editor service, verified TLS hello/status and unknown-selection no-mutation passed. Empty scenario QA fixture was accepted as normalized defaults.','not_executed':['desktop service run/reset','three-update prepared transforms/perception','v1/v2/v3/v4 compatibility battery','required invalid-load rejection','remaining selection/rejection residuals'],'cleanup':'Managed gateway disabled, public owner transport/subscription/journal resources released, audit claim released, no writer, private config/child marker restored, same-context render barrier and unsaved stage close passed. Natural Kit exit1 records assertion failure. Owned PID/listeners absent; credentials removed; existing Meta preserved.','profile_after':read(N/'profiles_after.json'),'proposal':'Use existing immutable Task30 nonexecuting invalid-lane fixture strategy in a versioned v4 helper; unchanged approved executable scenario/condition and load_failed assertion. Root admission required.','full_task_pass':False};save('verdict.json',outcome)
cp=q.load_checkpoint(E/'qa_cycle_17_native_renderer_census_v3/phase_checkpoint.json')
evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log')}
cp['checks'].append({'check_id':'T32-N1-native-residuals-v3','status':'FAIL','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['desktop','gateway','lifecycle'],'dependencies':read(H/'recipe.json'),'valid':False,'invalidation_reason':'QA empty scenario wrongly assumed invalid','dependency_facts':{'helper_freeze':sha(H/'freeze.json'),'recipe':read(H/'recipe.json'),'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json')},'evidence':evidence,'scope':'One launch, zero trials, invalid fixture assertion failed; remaining residual acceptance unexecuted'})
cp.update(state='N1_QA_CONTRACT_FAIL_TASK7_INCOMPLETE',verdict='FAIL',verdict_scope='N1_only',overall_qa_complete=False,classification='TEST_ERROR');assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# N1 v3 residual attempt: FAIL / TEST_ERROR

The QA invalid bundle used scenario={}; real public service normalization fills supported defaults and selected it. The production response was outcome=selected, selected_id=invalid, scenarioLoaded=true, running=false. The helper expected load_failed. Static ScenarioManager normalize/validate/apply source and the existing accepted Task30 negative-lane fixture establish TEST_ERROR. No production regression is established.

Eighteen native assertions passed and one failed. Desktop identity, disabled XR composition, approved scene/render barrier, same editor service, verified TLS production client hello/status and unknown-selection no-mutation passed. No PREPARE, START or trial ran. Intended desktop reset/compatibility/remaining selection cases remain NOT_EXECUTED. Eight offline phases reused; no warning/audio/browser replay.

Independent cleanup released the managed gateway, public owner sockets/workers/acceptor/subscription/journal and audit claim, observed no writer, restored private config/child marker, completed same-context render frames and closed the stage unsaved. Kit28252 exited naturally1 for the assertion. Owned PID/listeners absent, ephemeral credentials removed, existing Meta frontend preserved. No full N1 PASS.

Source54, frozen helpers, both anchors/Gate28, 2820 prior sealed entries and protected baselines exact. XR profile remains69fb67e5…; desktop bae970…→c8169e08719fa27187cac53f766d7cb4a055a22c7f086d57b084586eb2cb7d3a. Three safe settings absent; other drift UNKNOWN, no restore/exclusion. Proposed QA-only v4 uses the accepted Task30 copied invalid target_lane canary, rejected by public validation before traffic apply. Executable approved inputs, load_failed assertion and bounds unchanged. No production changes/runtime retry.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';text=manifest.read_text(encoding='utf-8');marker='## 11. Orchestrator routing decision'
entry='''### QA17 N1 v3 residual attempt — scoped FAIL / TEST_ERROR

Accepted desktop launch/scene/render/same-service/TLS hello/status and unknown-selection no-mutation passed. First failure: scenario={} QA fixture was normalized to defaults and selected instead of expected load_failed. TEST_ERROR, no PREPARE/START/trial. Eighteen native checks passed, one failed; residuals remain incomplete. Public owner cleanup passed, Kit28252 naturalexit1, owned processes/listeners/credentials absent. Source54/prior2820/protected baselines exact. Desktop profile bae970…→c8169e… drift UNKNOWN, safe three settings absent. Immutable qa_cycle_17_native_residuals_v3; proposed versioned nonexecuting invalid-lane fixture from accepted Task30, no production edit/count increment. Overall Task7 incomplete.

'''
assert entry.splitlines()[0] not in text;manifest.write_text(text.replace(marker,entry+marker,1),encoding='utf-8')
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),**{p:sha(N/p) for p in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint.json']}}))
