import json,sys
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];Q=E/'qa_cycle_17';H=Q/'browser_residual_v2'
sys.path.insert(0,str(R));sys.path.insert(0,str(Q))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(name,value):(N/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
before=read(N/'dependency_before.json');after=read(N/'dependency_after.json');source=o.snapshot()
assert before['source']==after['source']==source and source['count']==54 and not source['mismatches']
assert before['static_pins']==after['static_pins']==read(H/'recipe.json')['static_pins']
assert sha(H/'freeze.json')=='d9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
prior=(E/'qa_cycle_17_native_audit_post_v1/finalize.py').read_text();segment=prior[prior.index('prior_script='):prior.index('assert count==3012')]
ns={'read':read,'sha':sha,'E':E,'N':N};exec(segment,ns);count=ns['count']
base=E/'qa_cycle_17_native_audit_post_v1';assert sha(base/'sealed_hashes.json')=='9136e19a275ce6f5728962ac44fe178079da2aae115365937d3ca0b75360a740'
for p,h in read(base/'sealed_hashes.json').items():assert sha(base/p)==h;count+=1
assert count==3060
pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');package=read(N/'native_package_admission.json');samples=[json.loads(x) for x in (N/'native_samples.ndjson').read_text().splitlines()]
assert len(checks)==27 and all(x['passed'] for x in checks) and package['passed'] and len(package['checks'])==79
assert len(samples)==519 and all(x['runtime_state']=='empty' and x['trial_state']=='IDLE' and x['event_sequence']==0 and x['time_s']==0 and not x['events_fired'] and not x['logger_active'] for x in samples)
assert read(N/'quit.json')['trials']==0 and read(N/'exit.json')=={'code':0,'natural':True}
assert len((N/'command_journal.ndjson').read_text().splitlines())==1 and not list(N.glob('action_*.json'))
quality=read(N/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==519 and not quality['failed'] and not quality['sample_overflow']
assert not read(N/'control_profile.json')['armed'] and read(N/'https_shutdown.json')['returned'] and read(N/'credentials_cleanup.json')['all_absent']
cleanup=read(N/'final_owned_cleanup.json');assert not cleanup['owned_processes'] and not cleanup['listeners'] and not cleanup['temporary_D_proof_exists']
assert [x for x in read(N/'processes_before.json') if x['Name'].lower()=='metaxrsimulator.exe']==[x for x in read(N/'processes_after.json') if x['Name'].lower()=='metaxrsimulator.exe']
assert before['profile']['settings']==after['profile']['settings']
save('preservation.json',{'source54':source,'static_pins_exact':86,'prior_sealed_files_exact':count,'protected':pres,'profile_before':before['profile'],'profile_after':after['profile'],'other_profile_drift':'UNKNOWN','profile_exclusions':[],'preexisting_meta_unchanged':True,'final_cleanup':cleanup})
pending={'state':'ENROLLMENT_PENDING','verdict':None,'overall_qa_complete':False,'regular_production_count':16,'no_new_failure_or_cycle':True,'setup_scope':'Native package79/service/media17/PID listener/default TLS/normal cleanup only','native_assertions':27,'samples':519,'profile_experiment':'NOT_EXECUTED; prior quality evidence retained','participant_connect':'NOT_EXECUTED','confirmation_exit':'NOT_EXECUTED','loss_reconnect':'NOT_EXECUTED','trials':0,'command_entries':0,'native_exit':0,'parent_exit':0,'clean_owned_release':True,'source54_exact':True,'prior_sealed_exact':3060,'remaining':['Fresh owner manual enrollment for unchanged B1 remaining confirmation/EXIT/loss flow','Final independent evidence/security/confidence union after actual B1 proof'],'continuation':'No automatic lease. Same consolidated QA17 after owner returns and Root coordinates fresh bounded session; reverify current profile/dependencies and preserve eligible passes. No warning/audio/quality/happy-path replay.'}
save('operator_wait_checkpoint.json',pending)
cp=q.load_checkpoint(base/'phase_checkpoint.json');deps={'helper_freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'profile_before':before['profile'],'profile_after':after['profile'],'static_pins':after['static_pins']};paths=[p for p in after['static_pins'] if not Path(p).is_absolute()]+[str((H/p).relative_to(R)).replace('\\','/') for p in read(H/'freeze.json')['files']]
fp=q.fingerprint(R,paths,deps);evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log','.ndjson')}
for check_id,status,scope in [('T32-B1-native-setup-cleanup','PASS_CURRENT','Fresh package79/native17/default TLS;27 admission/cleanup assertions,natural0,zero trials'),('T32-B1-confirmation-EXIT','NOT_EXECUTED','No manual enrollment; no confirmation/EXIT or trial acceptance'),('T32-B1-loss-reconnect','NOT_EXECUTED','No manual enrollment; no input/session/profile loss action'),('T32-final-security-confidence-union','NOT_EXECUTED','Existing eligible proofs preserved; final union requires missing B1 facts')]:
 cp['checks'].append({'check_id':check_id,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source['sha256'],'reference':None,'domains':['browser','media','lifecycle'],'dependencies':deps,'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':deps,'evidence':evidence,'scope':scope})
cp.update(state='ENROLLMENT_PENDING',verdict=None,verdict_scope='incomplete B1; setup only passed',overall_qa_complete=False,classification=None);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# B1 incomplete: manual enrollment pending

No fresh manual Done arrived. Root directed normal shutdown at 23:43:41 UTC before browser actions. No participant Connect, selection, PREPARE, START, trial, loss action or command-journal entry occurred. Confirmation/EXIT/loss/reconnect remain NOT_EXECUTED. This is an operator dependency, not a newly observed production defect or a full Task7 verdict.

Independent original/warning anchors, Gate118/source54, 86 static pins and 3060 historical sealed files matched. Eight offline phases were eligible PASS_REUSED. New helper v2 changes only the reviewed snapshot bound13 to14; prior v1 remains exact. Fresh package79 checks and27 native admission/cleanup assertions passed, with same editor service, cloudxr-webrtc,17 settings and actual Kit17400-owned49100 listener. Default trusted HTTPS returned200. No repeated warning/audio/quality test ran.

The bounded evidence writer accepted/wrote519 samples without failure or overflow; all show EMPTY/IDLE,time0,event0,no logger/trial events. Its512-row convenience ring overwrote old entries; the complete NDJSON preserves all519. Profiling was never armed and no new timing-quality claim is made. Command journal contains only its header.

Kit17400 and parent25596 exited naturally0. Public media/gateway resources and claim released, XR inactive, runtime restored, same-context render barriers and unsaved stage close passed. HTTPS shutdown returned; owned PIDs/listeners absent, matching ephemeral C configurations/proof removed, approved temporary D proof absent, persistent TLS untouched and preexisting Meta unchanged. SourceUSD/source54/static pins/protected history remained exact.

XR user profile raw hash changed69fb67e5... to daba7643c0271211a1987e6fd8451e58b8ebce90ab266100b0aa4981d311933a. Three safe setting records remain identically absent; other drift UNKNOWN, no restoration or exclusion. A resumed runtime requires current-baseline verification. Existing warning placement, native Meta text/audio, desktop/protocol/reset, renewal, WSS isolation/ownership and PRE/POST audit proofs remain preserved with their precise provenance/limits.

Resume only the missing B1 confirmation/EXIT and supported loss/reconnect flow after fresh coordinated manual enrollment, then final evidence/resource/security reconciliation. No automatic lease or test replay; no full Task7 PASS, commit, push or merge.
''',encoding='utf-8')
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';text=manifest.read_text(encoding='utf-8');entry='''### QA17 B1 bounded session — incomplete manual enrollment

Fresh exact B1v2 setup passed package79/native27/defaultTLS, same service/media17/PID listener. No fresh manual Done before Root-directed stop; zero browser commands/trials and header-only journal, all519 complete samples EMPTY/IDLE. Kit17400/parent25596 natural0, writer joined, public resources/claim/profile/render/stage/HTTPS/credentials/process/listeners clean; preexisting Meta preserved. Source54/static86/prior3060/protected files exact. XR profile69fb…→daba7643… safe3 unchanged/other drift UNKNOWN. Immutable qa_cycle_17_browser_residual_v1 operator_wait_checkpoint preserves scoped setup PASS and B1 confirmation/EXIT/loss NOT_EXECUTED. No new production failure/count or full Task7 verdict; no automatic lease. Existing eligible proofs remain; final security/confidence union waits actual missing B1 coverage.

''';assert entry.splitlines()[0] not in text;manifest.write_text(text.replace('## 11. Orchestrator routing decision',entry+'## 11. Orchestrator routing decision',1),encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({'files':len(read(N/'sealed_hashes.json')),**{p:sha(N/p) for p in ['sealed_hashes.json','report.md','operator_wait_checkpoint.json','phase_checkpoint.json']}}))
