"""Independent scoped eligibility/freeze only; never native execution."""
from pathlib import Path
import sys,json,copy,difflib,subprocess,time,re
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
import source_expectations_confirm as o
from tools.qa import qa_harness as q
E=o.E;ROOT=o.ROOT;OLD=E/'qa_cycle_18/deleted_program_reentry_resume1_v1'
sha=o.sha;read=o.read
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (H/'freeze.json').exists()
runtime=o.facts();source=o.snapshot();assert not source['mismatches']
# Preserve original failed fixture output and successful tool-return output, no replay.
success='''TAP version 13
# Subtest: current zero pose then keyboard5/-5 and stable focus submit one pinch
ok 1 - current zero pose then keyboard5/-5 and stable focus submit one pinch
  ---
  duration_ms: 12.1324
  type: 'test'
  ...
# Subtest: stale initial pose refuses any input
ok 2 - stale initial pose refuses any input
  ---
  duration_ms: 8.2117
  type: 'test'
  ...
# Subtest: missing focus cannot submit or retry START
ok 3 - missing focus cannot submit or retry START
  ---
  duration_ms: 9.1834
  type: 'test'
  ...
1..3
# tests 3
# suites 0
# pass 3
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 85.8105
'''
(H/'helper_confirm_corrected.log').write_text(success,encoding='utf-8')
save('helper_confirm_corrected.json',{'exit':0,'count':3,'runtime':runtime,'output_origin':'Exact tool return chunk462fe8; not rerun','fixture_only_correction':'Windows temp path normalized to approved forward-slash output; driver unchanged','original_failure_preserved':sha(H/'helper_confirm.log'),'test_before':sha(H/'test_confirm_second_attempt1.txt'),'test_after':sha(H/'test_confirm_second.mjs')})
# A source review caught the post-confirm phase must retain the two-trial limit.
# Exercise this changed QA guard only; production input/composition are not repeated.
if not (H/'helper_guard_final.json').exists():
 started=time.monotonic();argv=[str(o.PYTHON),'-B','-m','unittest','discover','-s',str(H),'-p','test_phase_guard.py','-v']
 p=subprocess.run(argv,cwd=ROOT,capture_output=True,text=True,timeout=30)
 (H/'helper_guard_final.log').write_text(p.stdout+p.stderr,encoding='utf-8')
 save('helper_guard_final.json',{'exit':p.returncode,'argv':argv,'seconds':time.monotonic()-started,'runtime':runtime,'count':2,'change':'Retain count2 in confirmed phase; reject count3. Added positive post-confirm count2 fixture.'})
assert read(H/'helper_guard_final.json')['exit']==0
for n,count in [('input',8),('composition',24)]:
 r=read(H/(n+'.json'));assert r['exit']==0 and r['runtime_before']==runtime==r['runtime_after']
 text=(H/(n+'.log')).read_text();assert ('# tests '+str(count) in text if n=='input' else 'Ran 24 tests' in text)
history=[];total=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 entries=read(seal)
 for name,digest in entries.items():assert sha(ROOT/name if name.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/name)==digest,name
 total+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert total==4401
pres=o.preservation();assert not pres['failures']
save('history_verification.json',{'entries':total,'seals':history,'mismatches':[],'protected':pres})
oldcp=OLD/'phase_checkpoint_offline_resume.json';assert sha(oldcp)=='9b767ffa1ef593a7a483e00cacfdc5d380a758d146ef10fdb4191ae0c7e1b1c8'
cp=q.load_checkpoint(oldcp);comparisons=[];rows=[]
reasons={
'T32-project':'Validator reads desktop VERSION/config/modules/scenarios/conditions; developer JS and composition tests are not executed/read.',
'T32-usd':'Reads fixed scene and USD contract only; three delta paths are not dependencies.',
'T32-build':'Packages desktop extension/scenarios/conditions/interfaces; no client JS or test input.',
'T32-warning-helper16':'Exact Kit Python and helper inputs unchanged.',
'T32-diagnostic-console9':'Only explicit output namespace differs; schema/collector execution byte-equivalent after substitution.',
'T32-running-exit-helper4':'Only explicit output namespace differs; entire acquisition and focus dwell byte-equivalent after substitution.',
'T32-javascript':'Scoped59 only: prior63 minus oldinput4. App tests inject interaction and never invoke mount/developerControls; media tests inject interaction; security reads app/panel/enroll/client/media but not interaction. Other gateway tests have no developerControls execution. Changed pose call is inside developerControls, not module evaluation. Input8 is freshly executed separately.',
'T32-unittest':'Scoped493 only: prior517 minus composition24. Only changed Python path is composition test, no production Python change; other Python test modules do not read changed JS paths. Composition24 freshly executed separately.'}
for row in cp['checks']:
 ident=row['check_id']
 for n,h in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h
 if ident=='T32-composition-unit24':continue
 assert ident in reasons,ident
 old=row['fingerprint_facts'];assert old['metadata']['runtime']==runtime
 excluded=[f['path'] for f in old['files'] if f['path'] in o.DELTA]
 ref={k:copy.deepcopy(v) for k,v in old.items() if k!='digest'};ref['files']=[f for f in ref['files'] if f['path'] not in excluded];ref['digest']=q.sha256_json(ref)
 now=q.fingerprint(ROOT,[f['path'] for f in ref['files']],ref['metadata']);comparison=q.compare_fingerprints(ref,now);assert comparison['result']=='REUSE',ident
 record={'check_id':ident,'original_fingerprint':old,'projection_excludes':excluded,'reason':reasons[ident],'reference':ref,'current':now,'comparison':comparison,'evidence':row['evidence']};comparisons.append(record)
 r=copy.deepcopy(row);r.update(candidate=source,status='PASS_REUSED_SCOPED' if ident in ('T32-javascript','T32-unittest') else 'PASS_REUSED',valid=True,fingerprint_facts=now,fingerprint_digest=now['digest'],scope_count={'T32-javascript':59,'T32-unittest':493}.get(ident),scope_reason=reasons[ident],reference=sha(oldcp));rows.append(r)
# Confirm exact executable delta, not merely a broad file exclusion.
prior_input=E/'implementation/repair_18/post_abort_confirm/source.diff'
assert prior_input.exists()
interaction=(ROOT/'clients/xr_participant/interaction.js').read_text();assert interaction.count('  pose();\n')==1
assert interaction.index('  pose();\n')>interaction.index('export function developerControls')
for name in ('app.test.mjs','media.test.mjs','security.test.mjs'):
 text=(ROOT/'clients/xr_participant/tests'/name).read_text();assert 'developerControls(' not in text and 'mount(' not in text
python_refs=[]
for file in (ROOT/'tests').glob('test_*.py'):
 if file.name=='test_xr_interface_composition.py':continue
 text=file.read_text(encoding='utf-8')
 assert 'clients/xr_participant/interaction.js' not in text and 'clients/xr_participant/tests/input.test.mjs' not in text,str(file)
 python_refs.append({'path':str(file.relative_to(ROOT)),'sha256':sha(file)})
baseline=E/'qa_cycle_18/deleted_program_reentry_v1'
assert '# tests 63' in (baseline/'javascript.log').read_text() and 'Ran 517 tests' in (baseline/'unittest.log').read_text()
save('reuse_decision.json',{'source_delta':o.DELTA,'source_diff_sha256':sha(prior_input),'original_checkpoint_sha256':sha(oldcp),'comparisons':comparisons,'python_other_test_inventory':python_refs,'current_union':{'JS':'59 eligible prior cases +8 fresh input =67; not a fresh monolithic67 run','Python':'493 eligible prior cases +24 fresh composition =517; not a fresh monolithic517 run'},'old_full_aggregates_invalidated':True,'no_runtime_reuse_beyond_exact_scopes':True})
mapping={'domain_paths':{'developer_input':[p for p in o.DELTA if p.startswith('clients/')],'composition_test':['tests/test_xr_interface_composition.py']},'protected_domains':[]}
unaffected=[r for r in rows if r['check_id'] not in ('T32-javascript','T32-unittest')]
impact_cp={'checks':[{'check_id':r['check_id'],'status':'PASS_CURRENT','domains':['unaffected'],'dependencies':[],'fingerprint_digest':r['fingerprint_digest']} for r in unaffected]+[{'check_id':n,'status':'PASS_CURRENT','domains':['developer_input','composition_test'],'dependencies':[]} for n in ['T32-javascript','T32-composition-unit24','T32-unittest']]}
impact=q.repair_impact(list(o.DELTA),impact_cp,mapping,current_fingerprints={r['check_id']:r['fingerprint_digest'] for r in unaffected});assert impact['result']=='DETERMINATE'
assert {r['check_id'] for r in impact['checks'] if r['action']=='INVALIDATE'}=={'T32-javascript','T32-composition-unit24','T32-unittest'}
save('repair_impact.json',impact)
for phase,ident,count in [('input','T32-input8',8),('composition','T32-composition-unit24',24),('helper_guard_final','T32-focused-guard2',2),('helper_confirm_corrected','T32-confirm-driver3',3)]:
 rows.append({'check_id':ident,'status':'PASS_CURRENT','valid':True,'scope_count':count,'candidate':source,'runtime':runtime,'evidence':{str((H/(phase+s)).relative_to(ROOT)):sha(H/(phase+s)) for s in ('.json','.log')}})
save('phase_checkpoint_offline.json',{'schema_version':1,'task_id':'TASK-0032','regular_cycle':18,'checks':rows,'map':mapping,'runtime':'NOT_EXECUTED_HELD','overall_Task7_pass':False})
recipe=read(H/'recipe.json');recipe['status']='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION';recipe['static_pin_count']=len(recipe['static_pins']);save('recipe.json',recipe)
assert all(sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h for p,h in recipe['static_pins'].items())
package=read(H/'package_manifest.json');assert len(package['files'])==42 and all(sha(Path(package['path'])/p)==h for p,h in package['files'].items())
assert source==o.snapshot() and runtime==o.facts()
diff=[];unchanged={}
for file in sorted(H.iterdir()):
 if file.suffix not in ('.py','.mjs','.md') or file.name=='finalize_preparation.py':continue
 old=OLD/file.name
 if old.exists():
  if sha(old)==sha(file):unchanged[file.name]=sha(file)
  else:diff.extend(difflib.unified_diff(old.read_text(encoding='utf-8-sig').splitlines(True),file.read_text(encoding='utf-8-sig').splitlines(True),fromfile='prior/'+file.name,tofile='focused/'+file.name))
 else:diff.extend(difflib.unified_diff([],file.read_text(encoding='utf-8-sig').splitlines(True),fromfile='/dev/null',tofile='focused/'+file.name))
(H/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
for n in ('running_exit.mjs','console_capture.mjs'):
 assert (H/n).read_text()==(OLD/n).read_text().replace('qa_cycle_18_deleted_program_reentry_v1_resume1','qa_cycle_18_post_abort_confirm_v1')
save('verification.json',{'source':source,'runtime':runtime,'static_count':len(recipe['static_pins']),'renderer42':True,'history_entries':total,'unchanged_helper_files':unchanged,'profile':read(H/'current_profile.json'),'anchors':{'original':o.EXPECTED,'warning':o.WARNING_EXPECTED},'runtime_authorized':False})
(H/'report.md').write_text('''# Focused post-ABORT confirmation preparation

Only the known GEN2_CONFIRM_FOCUS failure and necessary ABORTED-state setup. Fresh input8/composition24 pass; scoped59 prior JS and493 prior Python cases remain eligible through explicit execution/dependency projections. Old full aggregates remain invalidated, not relabeled as fresh. Project/USD/build/helper16/console9/runningExit4 retained on exact applicable fingerprints and namespace equivalence. New phaseguard2 and confirmation driver3 pass. Initial fixture Windows slash mismatch remains preserved as TEST_ERROR; no production failure. The guard positive post-confirm count2 was corrected before freeze and tested, keeping the count3 rejection.

Source54 matches literal checkpoint2f2fc7f7; exactly three approved paths,51 unchanged. Both external anchors/Gate32/source/static/package42/current runtime and4401 sealed entries verified; protected data retained. Current profile653ad00... safe three records unchanged, other historic drift UNKNOWN. Fresh native admission required.

At most two unchanged no_warning trials/two Connect/two Enter/one running EXIT. First START/ABORT only supplies required ABORTED state. Generation2 must actually stream/decode BOTH views with current visible0/0; Ready STARTmodal then one keyboard5/-5 acquisition, stable focus>=250ms and one pinch. Native acceptedSTART2/ABORT1 must corroborate current input, no DOMConfirm/pose search/third entry/loss/warning/Meta/audio/quality replay. New independent error stops without investigation; CloudXR-only restart requires sealed cleanup and a fresh Root admission/manual enrollment. No credentials or native/browser execution, no full Task7 PASS.
''',encoding='utf-8')
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(H.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'files':len(read(H/'freeze.json')['files']),'static_count':len(recipe['static_pins']),'history':total,**{n:sha(H/n) for n in ('freeze.json','recipe.json','phase_checkpoint_offline.json','repair_impact.json','reuse_decision.json','scoped.diff','current_profile.json')}}))
