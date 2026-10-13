import json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_security_v1'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54 and all(sha(R/p)==h for p,h in source.items())
assert sha(H/'freeze.json')=='921d844651dd3e9ee5f64fe6bce0807107a4bda6af745e8f82be361717682b1f'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
recipe=read(H/'recipe.json');pins={p:sha(Path(p) if Path(p).is_absolute() else R/p) for p in recipe['static_pins']};assert pins==recipe['static_pins'];save('static_pins_after.json',pins)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
prior_script=(E/'qa_cycle_17/renderer_census_admit.py').read_text();history_code=prior_script[prior_script.index('count=0'):prior_script.index('reuse=[]')];namespace={'read':read,'sha':sha,'E':E,'N':E/'qa_cycle_17'};exec(history_code,namespace);count=namespace['count']
for folder,digest in [('qa_cycle_17_native_renderer_census_v3','1f8c31566e99048967a76c3b22fa40fe92bbb3e8a45a6de7a6f39c6c03a73a72'),('qa_cycle_17_native_residuals_v2','63e2b5e52c901ff931909cec0c14070563b4c5b357a883783176bd01c87a464e'),('qa_cycle_17_native_residuals_v3','6c2157128f2c30fdd6b4325eefb82fdde7ddad9eb3a2ca59e999f99a4d1913f1'),('qa_cycle_17_native_residuals_v4','03ee5aadbb704583d179caff357b313d6d29beae48e33e05008f15c81ee64917')]:
 base=E/folder;assert sha(base/'sealed_hashes.json')==digest
 for p,h in read(base/'sealed_hashes.json').items():assert sha(base/p)==h;count+=1
assert count==2921;pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');assert len(checks)==67 and all(x['passed'] for x in checks)
client=read(N/'client_result.json');assert client['pass'] and len(client['checks'])==19 and client['trial_count']==0 and client['verifiedTLS']
assert read(N/'exit.json')=={'code':0,'natural':True} and read(N/'quit.json')['trial_count']==0
identity=read(N/'ownership.json')['identity'];after=read(N/'processes_after.json');assert not any(p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc'] for p in after)
assert not read(N/'listeners_after.json') and read(N/'credentials_cleanup.json')['removed']
assert [p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe']==[p for p in after if p['Name'].lower()=='metaxrsimulator.exe']
assert len(read(N/'sentinel.json'))==2
journals={p.name:{'sha256':sha(p),'lines':len(p.read_text().splitlines())} for p in N.glob('*_journal.ndjson')};assert len(journals)==4 and all(x['lines']==1 for x in journals.values());save('audit_summary.json',{'journals':journals,'header_only':True,'admitted_lifecycle_attempts':0})
save('preservation.json',{'source54_exact':True,'prior_files_exact':count,'protected':pres,'owned_process_absent':True,'listeners':[],'preexisting_meta_unchanged':True,'credentials_removed':True,'exit':read(N/'exit.json'),'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json'),'other_profile_drift':'UNKNOWN','exclusions':[]})
summary={'result':'PASS','scope':'N2A native WSS sentinel, stage/service retirement and managed control ownership only','native_assertions':67,'client_assertions':19,'trials':0,'world_commands':0,'sentinel_local_positive':2,'sentinel_network_dispatch':0,'managed_cycles':3,'natural_exit':0,'source54_exact':True,'full_task_pass':False,'remaining':'Operational audit/fault/quarantine, browser confirmations/EXIT/loss/media ownership, remaining warning lifecycle and final confidence remain scoped outstanding requirements. No vendor media generic-relay or browser/Meta/media proof from N2A.'};save('verdict.json',summary)
cp=q.load_checkpoint(E/'qa_cycle_17_native_residuals_v4/phase_checkpoint.json');deps={'helper_freeze':sha(H/'freeze.json'),'recipe':recipe,'profiles_before':read(N/'profiles_before.json'),'profiles_after':read(N/'profiles_after.json'),'static_after':pins};paths=sorted(set(source)|{str((H/p).relative_to(R)).replace('\\','/') for p in read(H/'freeze.json')['files']}|{p for p in pins if not Path(p).is_absolute()});fp=q.fingerprint(R,paths,deps);evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log','.ndjson')}
for check_id,scope in [('T32-N2A-live-Kit-sentinel','Authenticated WSS malformed outer event rejected; two public local positive controls and zero network bus dispatch; no event/state/world mutation'),('T32-N2A-stage-retirement','Actual stage close retires socket/session and closes prior service; same source reopened, distinct existing editor service bound and remote status healthy'),('T32-N2A-managed-control-cycles','Three actual managed gateway disables/re-enables with connected production v4 clients; new sessions and single owner/writer/acceptor/subscription; individual prior resources released/no autostart'),('T32-N2A-owned-cleanup','Public sentinel/gateway resources released, child config/marker restored, barrier/unsaved stage close, natural0/owned absence/ephemeral credentials removed/sourceUSD exact')]:
 cp['checks'].append({'check_id':check_id,'status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['desktop','gateway','lifecycle','security'],'dependencies':deps,'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':deps,'evidence':evidence,'scope':scope})
cp.update(state='N2A_PASS_TASK7_INCOMPLETE',verdict='PASS',verdict_scope='N2A_only',overall_qa_complete=False,classification=None);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# N2A native isolation and ownership: scoped PASS

One frozen zero-trial run in accepted desktop Kit110.3 (owned PID26752), native67/client19 assertions, natural exit0. Eight unchanged offline phases reused; no browser/media/warning/audio trial replay.

Verified-TLS authenticated malformed WSS outer event closed (1006). The real Kit message-bus sentinel saw exactly two local positive controls, before and after the network case, and zero network deliveries. Service event sequence, EMPTY/time0/events/HMI/logger/timeline and in-memory root remained unchanged. This proves only this WSS boundary, not any vendor media relay.

Real stage close retired the connected socket/session and closed the original editor-owned service. Reopening the same source created a distinct current editor service; the same gateway bound it and production v4 status reconnected without automatic preparation/start. Three subsequent managed gateway disable/re-enable cycles each retired the connected socket, released the individual prior subscription/socket/worker/acceptor/writer/claim, established one new writer/acceptor and a distinct authenticated client session, and preserved service state. Four journals contain headers only, zero admitted lifecycle attempts.

Final sentinel/gateway release, private child config/marker restoration, same-context render barrier and unsaved stage close passed. Owned PID/listeners gone, ephemeral credentials removed, preexisting Meta process unchanged. Disk USD/source54/static pins/all2921 prior sealed files and protected baseline exact. Desktop profile b46c2744… changed to32068b7fecc386cd2062fc5f89de525da2825adc24c037712477a82f213d6e9a; XR69fb… unchanged. Three safe settings absent; other profile drift UNKNOWN, no exclusions/restoration.

N2A closes only the stated live WSS isolation, stage retirement and managed control ownership facts. Operational audit/fault/quarantine, browser confirmations/EXIT/loss/media ownership, remaining warning lifecycle and final confidence are not promoted to PASS. No overall Task7 PASS.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';text=manifest.read_text(encoding='utf-8');entry='''### QA17 N2A native isolation/ownership — scoped PASS

Zero trials/world commands, native67/client19 assertions in Kit26752/natural0. Verified-TLS malformed outer event produced zero Kit bus dispatch while two local controls reached the sentinel; no event/state/root mutation. Actual stage close retired authenticated socket/session and old service, reopen bound distinct current editor service. Three managed gateway disable/re-enable/reconnect cycles released every prior public owner resource and created one new owner/writer/acceptor without autostart. Final sentinel/config/marker/render/stage/credentials/process/listener cleanup passed; four header-only audit journals, zero lifecycle attempts. SourceUSD/source54/static pins/prior2921 exact. Desktop profile b46c…→32068b7… safe three absent/other drift UNKNOWN. Evidence qa_cycle_17_native_security_v1 immutable. This is WSS/control ownership evidence only; native fault/quarantine/browser-media/loss/confidence remain. No full Task7 PASS; count16 unchanged.

''';assert entry.splitlines()[0] not in text;manifest.write_text(text.replace('## 11. Orchestrator routing decision',entry+'## 11. Orchestrator routing decision',1),encoding='utf-8')
print(json.dumps({'files':len(read(N/'sealed_hashes.json')),**{p:sha(N/p) for p in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint.json']}}))
