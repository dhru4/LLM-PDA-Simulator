import json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_residuals_v2'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54 and all(sha(R/p)==h for p,h in source.items())
assert sha(H/'freeze.json')=='b220fe06aa8925c744796213c5c312099363628fade50bcccd98d76a3a0ad0f2'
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
pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');failed=[r for r in checks if not r['passed']];assert len(failed)==1 and failed[0]['name']=='desktop_app' and failed[0]['observed']=='llmpda.sim'
identity=read(N/'ownership.json')['identity'];after=read(N/'processes_after.json')
assert not any(p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc'] for p in after)
assert not read(N/'listeners_after.json') and read(N/'credentials_cleanup.json')['removed']
assert read(N/'exit.json')=={'code':1,'natural':True} and read(N/'quit.json')['trial_count']==0
before_meta=[p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe'];assert before_meta==[p for p in after if p['Name'].lower()=='metaxrsimulator.exe']
stub=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kernel/py/omni/kit/app/_app.pyi')
save('api_contract.json',{'path':str(stub),'sha256':sha(stub),'lines':list(range(69,73)),'text':stub.read_text().splitlines()[68:72],'actual_app_filename':'llmpda.sim','accepted_launch_app':read(N/'launch.json')['argv'][1],'finding':'Public stub does not promise the .kit suffix. The helper introduced that assumption; the exact accepted desktop app path and disabled XR composition facts support TEST_ERROR.'})
save('preservation.json',{'source54_exact':True,'prior_files_exact':count,'protected':pres,'owned_process_absent':True,'listeners':[],'preexisting_meta_unchanged':True,'credentials_removed':True,'exit':read(N/'exit.json'),'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json'),'other_profile_drift':'UNKNOWN','exclusions':[]})
outcome={'result':'FAIL','scope':'N1 native residual attempt only; Task7 remains incomplete','classification':'TEST_ERROR','first_failure':failed[0],'native_pass':sum(r['passed'] for r in checks),'native_fail':1,'trial_count':0,'client_requests':0,'not_executed':['approved scene load','desktop service run/reset','three-update prepared transforms/perception','v1/v2/v3/v4 client compatibility','selection/rejection residuals'],'cleanup':'Managed gateway disabled, audit claim released, no writer, private config/child marker restored, same-context render barrier and unsaved stage close passed. Natural Kit exit1 is the recorded assertion result, not clean acceptance. Owned PID/listeners absent; ephemeral credentials removed; existing Meta frontend unchanged.','profile':'XR hash unchanged. Desktop 8994db86… to bae970188293984725a2be4fbd48e2d57342d3c669b5f75259b43647c58e58e4; three safe settings absent, other drift UNKNOWN.','proposal':'New versioned QA-only exact app stem assertion llmpda.sim plus wrong-app fixtures; retain pinned launch argv and all other assertions. Root review before another runtime.','full_task_pass':False};save('verdict.json',outcome)
cp=q.load_checkpoint(E/'qa_cycle_17_native_renderer_census_v3/phase_checkpoint.json')
evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log')}
cp['checks'].append({'check_id':'T32-N1-native-residuals-v2','status':'FAIL','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['desktop','gateway','lifecycle'],'dependencies':read(H/'recipe.json'),'valid':False,'invalidation_reason':'QA app-name suffix assumption','dependency_facts':{'helper_freeze':sha(H/'freeze.json'),'recipe':read(H/'recipe.json'),'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json')},'evidence':evidence,'scope':'One launch, zero trials, first app-name assertion failed; residual acceptance unexecuted'})
cp.update(state='N1_QA_CONTRACT_FAIL_TASK7_INCOMPLETE',verdict='FAIL',verdict_scope='N1_only',overall_qa_complete=False,classification='TEST_ERROR');assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# N1 residual attempt: FAIL / TEST_ERROR

The first app-name assertion expected public `get_app_filename()` to end in `llmpda.sim.kit`; native Kit returned `llmpda.sim`. The accepted launcher argv names the exact pinned `apps/kit1103/llmpda.sim.kit`. Participant, Meta and streaming extensions were disabled. The installed public stub says “App filename. Name of a kit file” and does not prescribe the suffix. This is an unsupported QA predicate; no wrong-app production failure is established.

Ten native assertions passed and one failed. No approved scene load, Node client operation or scientific trial ran. The intended desktop/reset/compatibility/selection residuals remain NOT_EXECUTED. Eight eligible offline phases were reused; no warning/audio/browser tests repeated.

Independent cleanup released the managed gateway and audit claim, observed no writer, restored private config/child marker, completed same-context render frames and closed the stage unsaved. Kit28056 exited naturally with code1 for the recorded assertion. Owned PID/listeners are absent, ephemeral credentials removed and existing Meta frontend preserved. This is not a full native smoke PASS.

Source54, frozen helpers, both anchors/Gate28, 2795 prior sealed entries and protected baselines remain exact. XR profile remains69fb67e5…; desktop profile changed8994db86… tobae970188293984725a2be4fbd48e2d57342d3c669b5f75259b43647c58e58e4. Three allowed settings remain absent; other drift is UNKNOWN with no restore/exclusion. Proposed QA-only v3 accepts exactly the observed desktop app stem and tests wrong XR/desktop names while retaining the launch path pin and all runtime obligations. No production changes; no automatic runtime retry.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';text=manifest.read_text(encoding='utf-8');marker='## 11. Orchestrator routing decision'
entry='''### QA17 N1 v2 residual attempt — scoped FAIL / TEST_ERROR

One accepted desktop launch stopped before scene/trial/client work: public get_app_filename returned exact `llmpda.sim`, while the QA helper invented a `.kit` suffix requirement. Accepted pinned argv names llmpda.sim.kit; all three XR composition extensions were disabled. Ten checks passed, one failed; R08/R13/R14/R15 residuals remain unexecuted. Public cleanup completed and Kit28056 exited naturally1; owned listeners/process and credentials absent. Source54/prior2795/protected baselines exact. Desktop profile drift8994…→bae970… remains UNKNOWN, safe three settings absent. Immutable evidence at qa_cycle_17_native_residuals_v2; owner QA-only correction exception applies, no production change or repair count increment. Root review required for new versioned exact-stem helper. Overall Task7 incomplete.

'''
assert entry.splitlines()[0] not in text;manifest.write_text(text.replace(marker,entry+marker,1),encoding='utf-8')
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),**{p:sha(N/p) for p in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint.json']}}))
