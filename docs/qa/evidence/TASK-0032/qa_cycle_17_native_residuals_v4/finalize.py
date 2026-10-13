import json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_residuals_v4'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54 and all(sha(R/p)==h for p,h in source.items())
assert sha(H/'freeze.json')=='941559043dcaba0b4e7f55fb397693ff570c605ff046c215fb9cf1ac684e2da9'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
recipe=read(H/'recipe.json');current_pins={p:sha(Path(p) if Path(p).is_absolute() else R/p) for p in recipe['static_pins']};assert current_pins==recipe['static_pins'];save('static_pins_after.json',current_pins)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
prior_script=(E/'qa_cycle_17/renderer_census_admit.py').read_text();history_code=prior_script[prior_script.index('count=0'):prior_script.index('reuse=[]')];namespace={'read':read,'sha':sha,'E':E,'N':E/'qa_cycle_17'};exec(history_code,namespace);count=namespace['count']
for folder,digest in [('qa_cycle_17_native_renderer_census_v3','1f8c31566e99048967a76c3b22fa40fe92bbb3e8a45a6de7a6f39c6c03a73a72'),('qa_cycle_17_native_residuals_v2','63e2b5e52c901ff931909cec0c14070563b4c5b357a883783176bd01c87a464e'),('qa_cycle_17_native_residuals_v3','6c2157128f2c30fdd6b4325eefb82fdde7ddad9eb3a2ca59e999f99a4d1913f1')]:
 base=E/folder;assert sha(base/'sealed_hashes.json')==digest
 for p,h in read(base/'sealed_hashes.json').items():assert sha(base/p)==h;count+=1
assert count==2853;pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');assert checks and all(r['passed'] for r in checks)
clients={p.stem:read(p) for p in N.glob('client_*.json') if 'ownership' not in p.name};assert len(clients)==5 and all(v['pass'] and v['verifiedTLS'] for v in clients.values())
assert read(N/'exit.json')=={'code':0,'natural':True} and read(N/'quit.json')['trial_count']==1
identity=read(N/'ownership.json')['identity'];after=read(N/'processes_after.json');assert not any(p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc'] for p in after)
assert not read(N/'listeners_after.json') and read(N/'credentials_cleanup.json')['removed']
before_meta=[p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe'];assert before_meta==[p for p in after if p['Name'].lower()=='metaxrsimulator.exe']
reset=next(r for r in checks if r['name']=='reset_exact_three_updates')['observed'];assert reset['updates']==3
assert all(sha(Path(p['path']))==p['sha256'] and sha(N/p['copy'])==p['sha256'] for p in read(N/'saved_logs.json'))
save('preservation.json',{'source54_exact':True,'prior_files_exact':count,'protected':pres,'owned_process_absent':True,'listeners':[],'preexisting_meta_unchanged':True,'credentials_removed':True,'exit':read(N/'exit.json'),'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json'),'other_profile_drift':'UNKNOWN','exclusions':[]})
summary={'result':'PASS','scope':'N1 desktop/service/reset/protocol/selection residual phase only','native_assertions':len(checks),'client_assertions':{k:len(v['checks']) for k,v in clients.items()},'scientific_trials':1,'condition':'unchanged no_warning_control','reset':reset,'root_layer_diagnostic':read(N/'root_layer_diagnostic.json'),'source_usd_unchanged':True,'full_task_pass':False,'remaining':'Nonzero XR input-clear edge, browser confirmation/cancel/EXIT/loss, live security/sentinel/fault/quarantine and final confidence remain unexecuted or partially established. No GUI mouse/browser/Meta/media claim from this Node/native phase.'};save('verdict.json',summary)
cp=q.load_checkpoint(E/'qa_cycle_17_native_residuals_v3/phase_checkpoint.json');deps={'helper_freeze':sha(H/'freeze.json'),'recipe':recipe,'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json'),'static_after':current_pins};paths=sorted(set(source)|{str((H/p).relative_to(R)).replace('\\','/') for p in read(H/'freeze.json')['files']}|{p for p in current_pins if not Path(p).is_absolute()});fp=q.fingerprint(R,paths,deps);evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log','.ndjson','.csv')}
for check_id,scope in [('T32-N1-reset-three-updates','Actual prepared positions restored; time0/events/HMI/perception cleared after exactly3updates; nonzero input-clear not injected'),('T32-N1-desktop-service','Accepted desktop app with participant/Meta/streaming disabled; same editor-owned service public run/reset and unique saved logs'),('T32-N1-native-protocol-compatibility','Verified TLS production v1 direct and v2/v3/v4 wrapper shapes/rejections; default loader rejects3/4; explicit markers and final4 restored; managed releases'),('T32-N1-selection-rejections','Unknown ID no mutation, copied invalid lane load_failed without execution, same-ID reprepare, durable unprepared START denial, real PREPARE readiness, running select invalid_state without transition'),('T32-N1-owned-cleanup','Gateway/audit/writer/socket/subscription release, private config+env restoration, sourceUSD exact, render barrier/stageclose unsaved, natural0/owned absence/credentials removed')]:
 cp['checks'].append({'check_id':check_id,'status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['desktop','gateway','lifecycle'],'dependencies':deps,'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':deps,'evidence':evidence,'scope':scope})
cp.update(state='N1_PASS_TASK7_INCOMPLETE',verdict='PASS',verdict_scope='N1_only',overall_qa_complete=False,classification=None);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text(f'''# N1 native residual phase: scoped PASS

Frozen v4 ran once in accepted desktop Kit110.3, owned PID15352, with participant/Meta/streaming disabled. {len(checks)} native assertions and five verified-TLS production client sessions passed. Eight current offline phases were reused; no warning/audio/browser happyflow was replayed.

The sole editor-owned StudyService handled unknown ID rejection without mutation, nonexecuting invalid-lane load failure, repeated selection, durable unprepared START rejection and real PREPARE. One approved no_warning public desktop run started, running selection was rejected without transition, then public RESET restored prepared ego/front world positions within1e-5 after exactly three updates. Time0/events empty/HMI clear/perception null/logger inactive/timeline stopped were observed; logs remained unique and unchanged. Nonzero transient XR input was not injected and that edge remains unproved.

Production v1 direct snapshot and v2/v3/v4 wrapped status/rejection contracts passed in normal managed startup. Default loader accepts1/2 and rejects3/4; explicit child markers accept3/4. Final v4 worked. Each managed shutdown released audit claims/writers and, where public owner observations exist, sockets/workers/acceptor/subscription/journal. Subsequent same-port binding proves legacy transport release without private owner access.

Config/child marker restored; same-context render barrier and unsaved stage close passed; natural Kit exit0. Owned process/listeners absent, ephemeral credentials removed, existing Meta frontend unchanged. Source54, source USD, all2853 prior sealed entries, static pins and protected baseline exact. In-memory root hashes differ following intentional public world preparation and are diagnostic only. Desktop profilec8169e… changed tob46c2744c97084d63e720b76746323455e757f797ad93954ff0ad075a2c3ee66; XR69fb… unchanged. Three safe settings absent, other drift UNKNOWN, no restoration/exclusions.

This closes only the stated N1 residuals. Browser confirmation/cancel/EXIT/loss, live Kit security/sentinel/ownership/fault/quarantine, remaining warning lifecycle and final confidence are still required where not independently mapped to exact current proofs. R11 ordinary selected/stale renewal plus subsequent PREPARE is separately PASS_REUSED; no long renewal repeat. No overall Task7 PASS.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';text=manifest.read_text(encoding='utf-8');entry=f'''### QA17 N1 v4 residual phase — scoped PASS

One approved no_warning desktop trial; {len(checks)} native assertions and five verified-TLS production client sessions passed. Actual public run/RESET after3updates restored prepared transforms/time0/events/HMI/perception; logs not overwritten. Unknown/badload/repeat/unprepared/running rejection cases and managed v1/direct-v2/v3/v4 wrapped/default-explicit contracts passed. Same editor service throughout. Natural Kit15352 exit0; all owned resources/credentials released, sourceUSD/source54/prior2853 exact. Desktop profile c8169e…→b46c2744… safe three settings absent/other drift UNKNOWN. Immutable evidence qa_cycle_17_native_residuals_v4. Nonzero XR input reset and later browser/security/ownership/confidence remain incomplete; no full Task7 PASS. Prior v2/v3 failures preserved; regular count16 unchanged.

''';assert entry.splitlines()[0] not in text;manifest.write_text(text.replace('## 11. Orchestrator routing decision',entry+'## 11. Orchestrator routing decision',1),encoding='utf-8')
print(json.dumps({'native':len(checks),'client_assertions':summary['client_assertions'],'files':len(read(N/'sealed_hashes.json')),**{p:sha(N/p) for p in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint.json']}}))
