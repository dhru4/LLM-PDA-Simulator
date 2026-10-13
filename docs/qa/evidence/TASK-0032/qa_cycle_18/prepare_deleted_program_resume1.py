"""Output/profile-only resume; no test or runtime execution."""
from pathlib import Path
import sys,json,hashlib,shutil,copy,difflib
sys.dont_write_bytecode=True
E=Path('docs/qa/evidence/TASK-0032').resolve();ROOT=E.parents[3];OLD=E/'qa_cycle_18/deleted_program_reentry_v1';OUT=E/'qa_cycle_18/deleted_program_reentry_resume1_v1';RUN=E/'qa_cycle_18_deleted_program_reentry_v1'
sys.path.insert(0,str(OLD));import source_expectations_restore as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not OUT.exists()
assert sha(OLD/'freeze.json')=='893fa7357d16dfe090bec185880bfa0a2a734f20972a339a74394e6f009b23e3'
assert all(sha(OLD/n)==h for n,h in read(OLD/'freeze.json')['files'].items())
assert sha(RUN/'sealed_hashes.json')=='c7a8835c123ed8d58fc85cf10daa738e2178af63762c0cf167a8124e70fb850c'
assert all(sha(RUN/n)==h for n,h in read(RUN/'sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches']
runtime=o.facts();assert runtime==read(OLD/'unittest.json')['runtime_after']
assert sha(E/'orchestrator/pre_qa_30_deleted_program_ready.json')=='aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569'
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'))
assert profile['raw_sha256']=='8d342ff45abd28e418315706a67978abcfadd8689707a21255560f74955aa5f9'
assert profile==read(RUN/'dependency_after.json')['profile'] and profile['settings']==read(OLD/'current_profile.json')['settings']
recipe=read(OLD/'recipe.json');assert all(sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h for p,h in recipe['static_pins'].items())
package=read(OLD/'package_manifest.json');assert all(sha(Path(package['path'])/p)==h for p,h in package['files'].items())
history=[];count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 entries=read(seal)
 for p,h in entries.items():assert sha(ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p)==h
 count+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'count':len(entries)})
assert count==4139
pres=o.preservation();assert not pres['failures']
OUT.mkdir()
names=[p.name for p in OLD.iterdir() if p.suffix in ('.py','.mjs') and p.name not in ('verify_tier1.py','finalize_preparation.py')]+['package_manifest.json','browser_steps.md']
old_output='qa_cycle_18_deleted_program_reentry_v1';new_output=old_output+'_resume1'
changes={};diff=[]
for name in names:
 data=(OLD/name).read_bytes()
 if name in ('console_capture.mjs','running_exit.mjs','test_console_capture.mjs','test_running_exit.mjs','browser_steps.md'):
  text=data.decode('utf-8');updated=text.replace(old_output,new_output);data=updated.encode('utf-8')
  if updated!=text:
   assert updated.replace(new_output,old_output)==text
   changes[name]='Only explicit output namespace suffix changed'
   diff.extend(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='original/'+name,tofile='resume1/'+name))
 (OUT/name).write_bytes(data)
recipe.update(schema='task32_deleted_program_reentry_resume1_v1',profile_facts=profile,proposed_output=str((E/new_output).relative_to(ROOT)).replace('\\','/'),status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',runtime_authorized=False)
recipe['resume']={'prior_run_seal_sha256':sha(RUN/'sealed_hashes.json'),'prior_helper_freeze_sha256':sha(OLD/'freeze.json'),'prior_recipe_sha256':sha(OLD/'recipe.json'),'scope_bounds_unchanged':True,'reason':'Owner returns for same-cycle manual enrollment','source_changes':False,'tests_replayed':False}
save('recipe.json',recipe);save('current_profile.json',profile)
(OUT/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
cp=q.load_checkpoint(OLD/'phase_checkpoint_offline.json')
for row in cp['checks']:
 for n,h in row['evidence'].items():
  p=ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n
  assert sha(p)==h
 fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata'])['digest']==fp['digest']
cp.update(resume={'prior_checkpoint_sha256':sha(OLD/'phase_checkpoint_offline.json'),'all_recorded_dependency_fingerprints_exact':True,'output_only_helper_delta':changes,'tests_replayed':False,'profile_fresh_setup_required':True},runtime='NOT_EXECUTED_PENDING_ROOT_ADMISSION')
q.save_checkpoint(OUT/'phase_checkpoint_offline_resume.json',cp)
save('verification.json',{'source':source,'runtime':runtime,'profile':profile,'static_count':len(recipe['static_pins']),'renderer_count':len(package['files']),'history_files':count,'history':history,'preservation':pres,'changed_helper_namespace_only':changes,'unchanged_helper_files':{n:sha(OUT/n) for n in names if n not in changes},'prior_tests_retained':['63JS','composition24','Python517','console9','runningExit4','cleanup3','phaseguard','helper16','project','USD','build'],'anchors':{'original':o.EXPECTED,'warning':o.WARNING_EXPECTED},'runtime_authorized':False})
(OUT/'report.md').write_text('''# Same-cycle resume preparation

No source or executable behavior changes. Only explicit output namespace substitutions in console/running-exit drivers and matching fixtures; all other helper code byte-identical. Recipe retains exact scope/order/caps and binds actual current profile8d342ff... with three safe settings absent; other historical drift UNKNOWN, fresh native setup required. Source54/static93/renderer42, both anchored authorities/Gate30,4139 prior sealed entries and protected data exact. All nine offline checkpoint dependency fingerprints and original result evidence remain exact; no tests rerun for the reversible namespace substitution. Historical scopes are not promoted to current browser PASS.

Unique output qa_cycle_18_deleted_program_reentry_v1_resume1. Max2 unchanged no_warning trials/3Connect/3Enter/2EXIT; first ABORTED re-entry, then COMPLETE re-entry and final stopped profile loss only if preceding checks pass. Current repaired browser runtime still unexecuted. Fresh legitimate manual enrollment after native readiness; no stale Done/credentials. Runtime held pending Root exact admission. Same routed17.
''',encoding='utf-8')
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({'files':len(read(OUT/'freeze.json')['files']),'changed':changes,**{n:sha(OUT/n) for n in ['freeze.json','recipe.json','current_profile.json','phase_checkpoint_offline_resume.json','verification.json']}}))
