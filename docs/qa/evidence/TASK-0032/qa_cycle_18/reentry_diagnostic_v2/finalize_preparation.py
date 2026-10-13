"""Seal the scoped offline result and helper freeze, never runtime admission."""
import sys,json,copy,difflib
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import source_expectations_diag as o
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
assert count==3970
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
 excluded=[f['path'] for f in old['files'] if f['path'] in o.DELTA]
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
mapping={'domain_paths':{p:['diagnostic_js' if p.startswith('clients/') else 'composition_test'] for p in o.DELTA},'protected_domains':[]}
impact_cp={'checks':[{'check_id':r['check_id'],'status':'PASS_CURRENT','domains':['unaffected'],'dependencies':[],'fingerprint_digest':r['fingerprint_digest']} for r in rows]+[{'check_id':n,'status':'PASS_CURRENT','domains':['diagnostic_js','composition_test'],'dependencies':[]} for n in ['T32-javascript','T32-composition-unit24','T32-unittest']]}
impact=q.repair_impact(list(o.DELTA),impact_cp,mapping,current_fingerprints={r['check_id']:r['fingerprint_digest'] for r in rows});save('repair_impact.json',impact)
for phase,ident in [('helper_console','T32-diagnostic-console9'),('helper_cleanup','T32-cleanup-helper3'),('javascript','T32-javascript'),('composition','T32-composition-unit24'),('unittest','T32-unittest')]:
 r=o.read(HERE/(phase+'.json'));assert r['exit']==0 and r['runtime_before']==runtime==r['runtime_after']
 paths=list(source['sha256'])+[str(p.relative_to(o.ROOT)) for p in HERE.iterdir() if p.suffix in {'.py','.mjs'}]
 fp=q.fingerprint(o.ROOT,paths,{'runtime':runtime,'argv':r['argv'],'source_checkpoint':o.CHECKPOINT_SHA})
 rows.append({'check_id':ident,'status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['diagnostic_js','composition_test'] if phase in {'javascript','composition','unittest'} else ['qa_helper'],'dependencies':['runtime','source','helper'],'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':fp['metadata'],'evidence':{str((HERE/(phase+suffix)).relative_to(o.ROOT)):o.sha(HERE/(phase+suffix)) for suffix in ('.log','.json')}})
q.save_checkpoint(HERE/'phase_checkpoint_offline.json',{'schema_version':1,'task_id':'TASK-0032','regular_cycle':17,'checks':rows,'map':mapping,'runtime':'NOT_EXECUTED_PENDING_ROOT_ADMISSION','overall_Task7_pass':False})
recipe=o.read(HERE/'recipe.json');recipe['status']='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION';recipe['reused']=[r['check_id'] for r in rows if r['status']=='PASS_REUSED'];recipe['runtime_authorized']=False
save('recipe.json',recipe)
assert all(o.sha(Path(p) if Path(p).is_absolute() else o.ROOT/p)==h for p,h in recipe['static_pins'].items())
package=o.read(HERE/'package_manifest.json');assert len(package['files'])==42 and all(o.sha(Path(package['path'])/p)==h for p,h in package['files'].items())
assert source==o.snapshot()
old=o.E/'qa_cycle_18/reentry_v1';d=[]
for p in HERE.iterdir():
 if p.suffix in {'.py','.mjs','.md','.json'} and (old/p.name).is_file() and p.name not in {'freeze.json','tests.json','preparation_verification.json'}:
  d.extend(difflib.unified_diff((old/p.name).read_text(encoding='utf-8-sig').splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='reentry_v1/'+p.name,tofile='reentry_diagnostic_v2/'+p.name))
(HERE/'scoped.diff').write_text(''.join(d),encoding='utf-8')
(HERE/'report.md').write_text('''# Independent offline preparation — diagnostic-only re-entry v2

Tier1 PASS: fresh 57 JavaScript, 24 composition, full 517 Python, 9 finite-console and 3 cleanup fixtures. Three unaffected repository commands and helper16 are PASS_REUSED with exact projected dependency comparisons and original complete fingerprints retained. The old aggregate JavaScript/composition/Python results were invalidated and replaced, not relabeled.

Source54 matches the independently supplied checkpoint; exactly six approved paths differ from placement54, remaining48 are identical. Gate29 READY118 and both literal external anchor digests verified. All3970 prior sealed entries and protected baseline/accepted data remain exact. Runtime profile current712ef701... matches the admitted preparation baseline; historical unrelated profile drift remains UNKNOWN.

Native observer, bootstrap/preflight, IPC and strict independent finalization remain unchanged. Supervisor only imports the new exact-delta source expectation utility. Collector adds only the two-field sdk_factory enum record and changes explicit output binding; legacy five-field records remain separate. No raw error messages, getters, URLs, auth or network bodies are captured.

Runtime is NOT_EXECUTED and HELD for Root exact admission. Proposed acquisition is one EMPTY zero-trial session: two Connect/two Enter attempts separated by one stopped local EXIT. It cannot prove ABORTED/COMPLETE re-entry repair. No behavior repair or full Task7 PASS is claimed.
''',encoding='utf-8')
save('freeze.json',{'files':{p.name:o.sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'freeze':o.sha(HERE/'freeze.json'),'recipe':o.sha(HERE/'recipe.json'),'checkpoint':o.sha(HERE/'phase_checkpoint_offline.json'),'report':o.sha(HERE/'report.md'),'files':len(o.read(HERE/'freeze.json')['files']),'prior_entries':count,'runtime':'HELD'}))
