"""Seal the scoped offline result and helper freeze, never runtime admission."""
import sys,json,copy,difflib
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import source_expectations_restore as o
from tools.qa import qa_harness as q
def save(n,v):(HERE/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
oldcp=o.E/'qa_cycle_17/phase_checkpoint_offline.json';cp=q.load_checkpoint(oldcp)
runtime=o.facts();source=o.snapshot();assert not source['mismatches']
history=[];count=0
for seal in sorted(o.E.rglob('*sealed_hashes.json')):
 entries=o.read(seal)
 for p,h in entries.items():
  path=o.ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
  assert o.sha(path)==h,str(path)
 count+=len(entries);history.append({'path':str(seal.relative_to(o.ROOT)),'sha256':o.sha(seal),'files':len(entries)})
assert count==4076
save('history_verification.json',{'files_verified':count,'seals':history,'mismatches':[]})
comparisons=[];rows=[]
reasons={
 'T32-project':'validate_project.py only reads VERSION, desktop extension config/Python modules, scenarios and conditions; none of six changed client/test paths is read or imported.',
 'T32-usd':'validate_usd_paths.py reads the fixed source scene; no client JS or test module dependency.',
 'T32-build':'build_extension.py packages desktop extension, scenarios, conditions and scene interface/stimulus assets; client JS and composition test are not inputs.'}
for row in cp['checks']:
 ident=row['check_id']
 if ident not in {*reasons,'T32-warning-helper16'}:continue
 old=row['fingerprint_facts'];assert old['metadata']['runtime']==runtime
 # Preserve original complete fingerprint as evidence; project only the proven unrelated six paths out.
 excluded=[f['path'] for f in old['files'] if f['path'] in set(o.DELTA)|set(o.prior.DELTA)]
 if ident=='T32-warning-helper16':assert not excluded
 ref={k:copy.deepcopy(v) for k,v in old.items() if k!='digest'};ref['files']=[f for f in ref['files'] if f['path'] not in excluded];ref['digest']=q.sha256_json(ref)
 now=q.fingerprint(o.ROOT,[f['path'] for f in ref['files']],ref['metadata']);comparison=q.compare_fingerprints(ref,now);assert comparison['result']=='REUSE'
 evidence=row['evidence'];verified={}
 for name,h in evidence.items():
  path=o.E/'qa_cycle_17'/name
  assert o.sha(path)==h
  verified[str(path.relative_to(o.ROOT))]=h
 reason=reasons.get(ident,'Exact helper file set, Kit Python binary pin and recorded runtime unchanged; no dependency on new diagnostic JS or composition test.')
 if ident=='T32-warning-helper16':assert o.sha(Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe'))==old['metadata']['kit_python_sha256']
 record={'check_id':ident,'original_checkpoint':str(oldcp.relative_to(o.ROOT)),'original_checkpoint_sha256':o.sha(oldcp),'original_fingerprint':old,'projection_excludes':excluded,'reason':reason,'reference':ref,'current':now,'comparison':comparison,'evidence_verified':verified}
 comparisons.append(record)
 r=copy.deepcopy(row);r.update(status='PASS_REUSED',valid=True,candidate=source,fingerprint_facts=now,fingerprint_digest=now['digest'],reference=o.sha(oldcp),invalidation_reason=None)
 r['provenance']=q.make_reuse_evidence(check_id=ident,source_task='TASK-0032',source_cycle=row['origin']['cycle'],source_commit=row['origin']['commit'],current_candidate=o.CHECKPOINT_SHA,fingerprint_facts=now,dependency_facts={'runtime':runtime,'original_checkpoint_sha256':o.sha(oldcp),'proof':record},reason=reason)
 rows.append(r)
save('reuse_decision.json',{'source_delta':o.DELTA,'comparisons':comparisons,'aggregate_invalidated':['T32-javascript','T32-composition-unit24','T32-unittest'],'no_native_or_behavioral_repair_claim':True,'protected_inputs_receipt':'independent_admission.json'})
mapping={'domain_paths':{'panel_gl':[p for p in o.DELTA if p.startswith('clients/')],'composition_test':['tests/test_xr_interface_composition.py']},'protected_domains':[]}
assert all(q.domains_for_path(p,mapping['domain_paths']) for p in o.DELTA)
impact_cp={'checks':[{'check_id':r['check_id'],'status':'PASS_CURRENT','domains':['unaffected'],'dependencies':[],'fingerprint_digest':r['fingerprint_digest']} for r in rows]+[{'check_id':n,'status':'PASS_CURRENT','domains':['panel_gl','composition_test'],'dependencies':[]} for n in ['T32-javascript','T32-composition-unit24','T32-unittest']]}
impact=q.repair_impact(list(o.DELTA),impact_cp,mapping,current_fingerprints={r['check_id']:r['fingerprint_digest'] for r in rows})
assert impact['result']=='DETERMINATE'
assert {r['check_id'] for r in impact['checks'] if r['action']=='REUSE'}=={r['check_id'] for r in rows}
assert {r['check_id'] for r in impact['checks'] if r['action']=='INVALIDATE'}=={'T32-javascript','T32-composition-unit24','T32-unittest'}
save('repair_impact.json',impact)
for phase,ident in [('helper_console','T32-diagnostic-console9'),('helper_running_exit','T32-running-exit-helper4'),('javascript','T32-javascript'),('composition','T32-composition-unit24'),('unittest','T32-unittest')]:
 r=o.read(HERE/(phase+'.json'));assert r['exit']==0 and r['runtime_before']==runtime==r['runtime_after']
 paths=list(source['sha256'])+[str(p.relative_to(o.ROOT)) for p in HERE.iterdir() if p.suffix in {'.py','.mjs'}]
 fp=q.fingerprint(o.ROOT,paths,{'runtime':runtime,'argv':r['argv'],'source_checkpoint':o.CHECKPOINT_SHA})
 rows.append({'check_id':ident,'status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['panel_gl','composition_test'] if phase in {'javascript','composition','unittest'} else ['qa_helper'],'dependencies':['runtime','source','helper'],'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':fp['metadata'],'evidence':{str((HERE/(phase+suffix)).relative_to(o.ROOT)):o.sha(HERE/(phase+suffix)) for suffix in ('.log','.json')}})
q.save_checkpoint(HERE/'phase_checkpoint_offline.json',{'schema_version':1,'task_id':'TASK-0032','regular_cycle':17,'checks':rows,'map':mapping,'runtime':'NOT_EXECUTED_PENDING_ROOT_ADMISSION','overall_Task7_pass':False})
recipe=o.read(HERE/'recipe.json');recipe['status']='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION';recipe['reused']=[r['check_id'] for r in rows if r['status']=='PASS_REUSED'];recipe['runtime_authorized']=False
recipe['helper_tests']='Fresh console9/runningExit4; unchanged cleanup3 and phaseGuard exact prior proofs reused.'
recipe['static_pin_count']=len(recipe['static_pins'])
save('recipe.json',recipe)
assert all(o.sha(Path(p) if Path(p).is_absolute() else o.ROOT/p)==h for p,h in recipe['static_pins'].items())
package=o.read(HERE/'package_manifest.json');assert len(package['files'])==42 and all(o.sha(Path(package['path'])/p)==h for p,h in package['files'].items())
assert source==o.snapshot()
old=o.E/'qa_cycle_18/combined_reentry_v3';d=[]
for name in ['supervisor.py','running_exit.mjs','test_running_exit.mjs','console_capture.mjs','diagnostic_schema.mjs','browser_steps.md']:
 d.extend(difflib.unified_diff((old/name).read_text(encoding='utf-8-sig').splitlines(True),(HERE/name).read_text(encoding='utf-8-sig').splitlines(True),fromfile='combined_reentry_v3/'+name,tofile='deleted_program_reentry_v1/'+name))
(HERE/'scoped.diff').write_text(''.join(d),encoding='utf-8')
unchanged=['bootstrap.py','preflight.py','package_manifest.json','observation.py','residual_observation.py','publication.py','native_observer.py','phase_guard.py','cleanup_steps.py','test_cleanup_steps.py','test_phase_guard.py']
assert all(o.sha(HERE/n)==o.sha(old/n) for n in unchanged)
cleanup=o.E/'qa_cycle_18/reentry_diagnostic_v2'
assert o.read(cleanup/'helper_cleanup.json')['exit']==0
assert o.read(cleanup/'helper_cleanup.json')['runtime_after']==runtime
assert all(o.sha(HERE/n)==o.sha(cleanup/n) for n in ['cleanup_steps.py','test_cleanup_steps.py'])
assert o.read(old/'tests.json')[0]['exit_code']==0
oldpins=o.read(old/'recipe.json')['static_pins']
assert all(oldpins[p]==h for p,h in recipe['static_pins'].items() if p.endswith('/python.exe') or p.endswith('\\python.exe'))
save('helper_reuse.json',{'status':'PASS_REUSED','unchanged_helpers':{n:o.sha(HERE/n) for n in unchanged},'phase_guard':{'result':o.read(old/'tests.json')[0],'tests_sha256':o.sha(old/'tests.json'),'log_sha256':o.sha(old/'affected_test_0.log'),'source':str(old.relative_to(o.ROOT))},'cleanup3':{'result_sha256':o.sha(cleanup/'helper_cleanup.json'),'log_sha256':o.sha(cleanup/'helper_cleanup.log'),'source':str(cleanup.relative_to(o.ROOT))},'runtime':runtime,'no_reexecution':True})
(HERE/'report.md').write_text(f"""# Independent preparation: deleted-program re-entry v1

Fresh Tier1 PASS: 63 JS, composition24, full517 Python, console9, running-exit4. Project/USD/build and helper16 are PASS_REUSED with exact objective dependency projections and original fingerprints preserved. Cleanup3 and phase-guard fixtures are reused on exact helper and runtime pins. Impact is DETERMINATE: four unaffected checks REUSE; three affected aggregates INVALIDATE before their fresh PASS replacement.

Source54 matches Root literal a0417150...: exactly panel.js/media.test/composition changed, other51 preserved against b4a843... . Gate30 READY118 and both independently supplied external canonical anchors verified. All{count} prior sealed entries verified. Protected baseline/accepted evidence checks remain exact. Current raw profile98c96ab5... is declared; unrelated historic drift UNKNOWN, fresh native admission required. Static pins: {len(recipe['static_pins'])}; renderer42 exact.

Production public GL model repair prevents restoring a marked-deleted current program. Fresh deterministic tests prove the supported predicate; no retrospective historical inner WebGL cause or runtime fix is claimed. Native/helper guards are unchanged; supervisor only imports the versioned literal-source utility. Existing finite SDK enum/legacy records are retained without raw messages/getters/auth. Prior Meta/audio/native desktop/audit/security proofs are not replayed or promoted beyond their established scope. Old browser warning pixels remain historical; this session must freshly prove affected panel/media in each generation.

One shared session requested: first no_warning running EXIT/ABORT is an unavoidable ABORTED-state input to repaired-boundary generation2, not a broad repeated acceptance battery. If restored, second no_warning natural completion supplies exact COMPLETE-state generation3. Final stopped public native-profile loss and strict cleanup follow only if preceding checks pass. Max2 trials/3 Connect/3 Enter; no additional EMPTY session, warning/audio/Meta/quality replay or automatic retry. Both subsequent generations require Connected, stream_started and actual BOTH decoded imagery separately. First failure stops/seals. Final security/confidence is a provenance union, never inferred from unit tests.

Runtime NOT_EXECUTED, HELD for Root exact admission. No credentials generated or production edits. No full Task7 PASS.
""",encoding='utf-8')
save('freeze.json',{'files':{p.name:o.sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'freeze':o.sha(HERE/'freeze.json'),'recipe':o.sha(HERE/'recipe.json'),'checkpoint':o.sha(HERE/'phase_checkpoint_offline.json'),'report':o.sha(HERE/'report.md'),'files':len(o.read(HERE/'freeze.json')['files']),'prior_entries':count,'runtime':'HELD'}))
