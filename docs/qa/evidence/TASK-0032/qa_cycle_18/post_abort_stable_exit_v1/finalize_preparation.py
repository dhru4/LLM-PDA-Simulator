from pathlib import Path
import sys,json,copy,difflib
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import source_expectations_confirm as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
E=o.E;ROOT=o.ROOT;OLD=E/'qa_cycle_18/post_abort_confirm_v1';read=o.read;sha=o.sha
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (H/'freeze.json').exists()
approval=E/'orchestrator/exit_stale_setup_design_approval_20261011.json';design=E/'research/exit_stale_setup_review_20261011.md'
assert sha(approval)=='e196f951c87a21c12fe736e5a67d771aa5be21461245b701a263426be4eab235' and sha(design)=='4761772971b758ce7ea1040a8c904d666fa6ebc87484175419d844d505f281c0'
source=o.snapshot();runtime=o.facts();assert not source['mismatches'];assert runtime==read(OLD/'independent_admission.json')['runtime']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a';assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
gate=E/'orchestrator/pre_qa_32_post_abort_confirm_ready.json';assert sha(gate)=='aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a'
assert all(sha(OLD/n)==v for n,v in read(OLD/'freeze.json')['files'].items())
profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'));assert profile['raw_sha256']=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac';assert profile['settings']==read(OLD/'current_profile.json')['settings'];save('current_profile.json',profile)
recipe=read(OLD/'recipe.json');recipe.update(schema='task32_post_abort_stable_exit_v1',status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',routed_rework_label=19,regular_production_count=18,profile_facts=profile,proposed_output='docs/qa/evidence/TASK-0032/qa_cycle_18_post_abort_stable_exit_v1',runtime_authorized=False)
recipe['counter_exception']='QA-only setup timing correction; historical routed19 retained, regular count18 unchanged.'
recipe['static_pins'][str(approval.relative_to(ROOT)).replace('\\','/')]=sha(approval);recipe['static_pins'][str(design.relative_to(ROOT)).replace('\\','/')]=sha(design);recipe['static_pin_count']=len(recipe['static_pins'])
recipe['stable_exit_gate']=read(approval)['predicate'];recipe['stable_exit_wait_bounds']=read(approval)['wait_bounds'];recipe['exit_acquisition_s']=3.25;recipe['command_ttl_reserve_s']=2;recipe['other_reserve_s']=.5
recipe['phases']['A']='Same firstSTART, then existing native_current postTOR MANUAL_DRIVING/event/logger/fresh owned sample with margin>=5.75; single3.25s EXIT/Confirm, accepted durableABORT and fresh stopped truth before generation2.'
recipe['helper_tests']='Fresh6 affected pure gate/driver fixtures only. Existing source/offline/phaseguard/console/secondConfirm and cleanup proofs eligible by exact applicable execution mapping; old whole runningExit4 is invalidated for this split driver.'
recipe['script']='browser_recipe.md';recipe['stable_gate_source']='Existing native_current.json only; no timeline field invented. Original native outcome checks retain public timeline assertions.'
save('recipe.json',recipe)
assert all(sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h for p,h in recipe['static_pins'].items())
package=read(H/'package_manifest.json');assert len(package['files'])==42 and all(sha(Path(package['path'])/p)==h for p,h in package['files'].items())
unchanged=recipe['runtime_files']+['supervisor.py','source_expectations_confirm.py','cleanup_steps.py','diagnostic_schema.mjs'];assert all(sha(H/n)==sha(OLD/n) for n in unchanged)
for n in ('console_capture.mjs','confirm_second.mjs'):assert (H/n).read_text()==(OLD/n).read_text().replace('qa_cycle_18_post_abort_confirm_v1','qa_cycle_18_post_abort_stable_exit_v1')
old_driver=(OLD/'running_exit.mjs').read_text();new_driver=(H/'running_exit.mjs').read_text();start='export function button';end='// One managed CUA call'
assert old_driver[old_driver.index(start):old_driver.index(end)].strip()==new_driver[new_driver.index(start):new_driver.index('const attempted=')].strip()
cpfile=E/'qa_cycle_18/post_abort_confirm_checkpoint_validated.json';assert sha(cpfile)=='3cdec03462611eda866f31d6c77856a66b85b88c1f13b6c5564d42e2c7f6626c';cp=q.load_checkpoint(cpfile);assert not q.validate_checkpoint(cp);rows=[];comparisons=[]
for original in cp['checks']:
 ident=original['check_id'];fp=original['fingerprint_facts'];assert q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])['digest']==fp['digest']
 for n,h in original['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h
 if ident=='T32-running-exit-helper4':continue
 row=copy.deepcopy(original);row['status']='PASS_REUSED';reason='Exact prior applicable inputs/runtime/results preserved; current production source unchanged.'
 if ident=='T32-confirm-driver3':reason+=' SecondConfirm only namespace differs; imported button/focus/stableFocus implementations byte-identical despite changed unrelated runningExit function.'
 if ident=='T32-diagnostic-console9':reason+=' Collector/schema only output namespace changes.'
 row['provenance']=q.make_reuse_evidence(check_id=ident,source_task=row['origin']['task'],source_cycle=row['origin']['cycle'],source_commit=row['origin']['commit'],current_candidate=o.CHECKPOINT_SHA,fingerprint_facts=fp,dependency_facts={'runtime':runtime,'prior_checkpoint_sha256':sha(cpfile),'exact_unchanged_helpers':{n:sha(H/n) for n in unchanged},'inherited_scoped_projection':original.get('provenance'),'scope_count':original.get('scope_count')},reason=reason);row['reference']=sha(cpfile);rows.append(row)
 comparisons.append({'check_id':ident,'result':'REUSE','fingerprint':fp['digest'],'reason':reason})
tests=read(H/'helper_stable_exit.json');assert tests['exit']==0;assert '# tests 6' in (H/'helper_stable_exit.log').read_text() and '# fail 0' in (H/'helper_stable_exit.log').read_text()
fp=q.fingerprint(ROOT,[str((H/n).relative_to(ROOT)) for n in ('stable_exit_gate.mjs','running_exit.mjs','test_stable_exit.mjs')],{'runtime':runtime,'approved_contract_sha256':sha(approval)})
rows.append({'check_id':'T32-stable-exit-helper6','status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':18,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['qa_stable_exit'],'dependencies':['runtime','approved_QA_contract','helper'],'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'scope_count':6,'evidence':{str((H/('helper_stable_exit'+s)).relative_to(ROOT)):sha(H/('helper_stable_exit'+s)) for s in ('.log','.json')}})
q.save_checkpoint(H/'phase_checkpoint_offline.json',{'schema_version':1,'task_id':'TASK-0032','regular_cycle':18,'routed_rework_label':19,'checks':rows,'original_checkpoint_sha256':sha(cpfile),'old_running_exit4':'INVALIDATED_QA_DRIVER_ONLY; replaced by6 affectedfixtures; historical result preserved','production_delta':[],'current_union_inherited':cp['schema_correction']['coverage_union'],'runtime':'NOT_EXECUTED_HELD','overall_Task7_pass':False})
assert not q.validate_checkpoint(q.load_checkpoint(H/'phase_checkpoint_offline.json'))
save('reuse_decision.json',{'production_delta':[],'checks':comparisons,'invalidated':['T32-running-exit-helper4 wholebatch'],'fresh':['T32-stable-exit-helper6'],'prior_frozen42_preserved':True,'no_production_or_unrelated_tests_replayed':True})
history=[];total=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 entries=read(seal)
 for n,h in entries.items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n)==h
 total+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert total==4492;pres=o.preservation();assert not pres['failures']
save('verification.json',{'source':source,'runtime':runtime,'static_count':len(recipe['static_pins']),'renderer42':True,'prior_entries':total,'seals':history,'protected':pres,'unchanged_helpers':{n:sha(H/n) for n in unchanged},'profile':profile,'anchors':{'original':o.EXPECTED,'warning':o.WARNING_EXPECTED},'checkpoint_validator_errors':[],'runtime_authorized':False})
(H/'browser_recipe.md').write_text('''# Stable-state setup, same focused post-ABORT confirmation

Root exact admission required; no runtime yet. Source54/Gate32/anchors unchanged. Package/native17/sole service/trustedTLS before new manual enrollment; no secret automation. Existing finite900/780/840 and trial120wall/20sim/3000updates unchanged. Max2 unchanged no_warning trials,2 Connect/Enter,one runningEXIT; no recovery/thirdgeneration/newloss/Meta/warning/audio/quality replay.

First generation actual BOTH decoded and ordinary selection/Prepare/Ready, modalSTART acquired simulatedfocus5/-5. `runningExit(ax,out,expectedIdentity)` executes in ONE managed CUA call. Pass the exact current owned Kit identity previously read from current output ownership.json and independently matched to native admission, not an old PID. Initial stableConfirm>=250ms and one START pinch unchanged. Observe Running, then bound reads of current output native_current.json:6s/24reads/250ms/64KiB each, owned identity/native_ready binding, actual MANUAL_DRIVING/event diagnostic_early_tor/loggeractive, finite nonnegative time, sampleage0..1s,11-time-age>=5.75. No fixed-sleep inference, timeline field invention, source edit or publisher change. After qualification immediately ordinary EXIT/Confirm with visible expectedpose/stablefocus/dwell,3.25s elapsed limit including observations. No extra blind pinch after timeout; never retry START/ABORT.

Gate unavailable/stale/margin insufficient, rejected/uncertainABORT, or anynewerror means preserve and stop/cleanup. Successful acquisition alone is not acceptedABORT: existing journal must show accepted+durable and public state/logger/timeline stopped, prior existing phaseguard unlock only after truthful ABORTED. Same snapshot IPC labels/nativeobserver/publication unchanged. Retain exact fresh state before generation2 and disposal.

Only success permits original second ordinary Connect/Enter actual newConnected/stream/BOTHdecoded/noautoSTART, visiblecurrent0/0 and counters, Ready/STARTmodal. Unchanged secondConfirm driver (namespace only) does keyboard5/-5, continuousConfirmfocus>=250ms, onepinch, exact secondSTART receipt/currentgeneration ownership. No DOMConfirm fallback or pose-search. Let the existing short trial stop for safe cleanup, no separate completion test. No new diagnosis/tests during runtime.

Normal pagehide/ownedstop/naturalexit/strictidentity/credential removal/profile/source/history verification; no leaseextension. CloudXR-only restart requires separate Root admission and freshmanualDone. Historical stale operand remains UNKNOWN; this fixture correction is not historical production PASS. Regular18, routed19 history retained under owner QA exception. Runtime NOT_EXECUTED pending exact Root review.
''',encoding='utf-8')
diff=[]
for file in sorted(H.iterdir()):
 if file.suffix not in ('.py','.mjs','.md') or file.name=='finalize_preparation.py':continue
 old=OLD/file.name
 a=old.read_text().splitlines(True) if old.exists() else []
 diff.extend(difflib.unified_diff(a,file.read_text().splitlines(True),fromfile='prior/'+file.name if old.exists() else '/dev/null',tofile='stable/'+file.name))
(H/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(H.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'files':len(read(H/'freeze.json')['files']),'static_count':len(recipe['static_pins']),'history':total,**{n:sha(H/n) for n in ('freeze.json','recipe.json','phase_checkpoint_offline.json','scoped.diff','reuse_decision.json','current_profile.json')}}))
