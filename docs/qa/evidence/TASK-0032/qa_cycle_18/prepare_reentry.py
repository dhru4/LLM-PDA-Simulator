import json,shutil,hashlib,difflib,sys
from pathlib import Path
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent;E=Q.parent;OLD=E/'qa_cycle_17/browser_residual_v2';NEW=Q/'reentry_v1';NEW.mkdir(exist_ok=False)
for name in ('bootstrap.py','native_observer.py','observation.py','package_manifest.json','preflight.py','publication.py','residual_observation.py','supervisor.py'):
 shutil.copyfile(OLD/name,NEW/name)
s=(NEW/'supervisor.py').read_text();s=s.replace('sys.path.insert(0,str(ROOT));sys.path.insert(0,str(N));sys.path.insert(0,str(HERE))','sys.path.insert(0,str(ROOT));sys.path.insert(0,str(N));sys.path.insert(0,str(E/"qa_cycle_17"));sys.path.insert(0,str(HERE))\nfrom cleanup_steps import run_steps, require_same_identity')
s=s.replace("'max_trials':2","'max_trials':1")
a=s.index(' finally:\n  save(\'exit.json\'');b=s.index('\nif __name__',a)
s=s[:a]+''' finally:
  actions=[]
  def shutdown_https():
   server.shutdown();save('https_shutdown.json',{'returned':True})
  def cleanup_helpers():
   after=inventory();errors=[]
   if identity is None:return
   for target in after:
    if target['ParentProcessId']!=identity['ProcessId'] or target['ProcessId'] in {x['ProcessId'] for x in processes} or target['Name'].lower() not in ('omni.telemetry.transmitter.exe','nvngx_update.exe'):continue
    current=next((x for x in inventory() if x['ProcessId']==target['ProcessId']),None)
    if current is None:
     actions.append({'identity':target,'already_absent':True});continue
    try:
     require_same_identity(target,current)
     cleanup_script="$p=Get-CimInstance Win32_Process -Filter 'ProcessId="+str(int(target['ProcessId']))+"'; if($null -ne $p){if($p.ParentProcessId -ne "+str(int(identity['ProcessId']))+" -or $p.CreationDate.ToUniversalTime().ToString('o') -ne '"+target['CreationUtc']+"' -or $p.ExecutablePath -ne '"+target['ExecutablePath'].replace("'","''")+"'){throw 'identity mismatch'};Stop-Process -Id $p.ProcessId -Force}"
     subprocess.run(['powershell','-NoProfile','-Command',cleanup_script],check=True)
     actions.append({'identity':target,'terminated_after_native_exit':True})
    except Exception as error:
     errors.append({'expected':target,'observed':current,'error_name':type(error).__name__,'guard_bypassed':False})
   save('owned_helper_cleanup.json',{'actions':actions,'failures':errors})
   if errors:raise AssertionError('owned_helper_identity_or_cleanup')
  def cleanup_credentials():
   removed=[]
   for name,digest in private_hashes.items():
    path=PRIVATE/name
    if path.exists():assert sha(path)==digest;path.unlink();removed.append(name)
   save('credentials_cleanup.json',{'removed':removed,'all_absent':all(not (PRIVATE/name).exists() for name in private_names),'persistent_TLS_untouched':True})
  errors=run_steps([
   ('native_exit_receipt',lambda:save('exit.json',{'code':code,'natural':natural})),
   ('media_before_shutdown',lambda:save('media_before_shutdown.json',server.get_media_outcomes())),
   ('https_shutdown',shutdown_https),
   ('media_after_shutdown',lambda:save('media_after_shutdown.json',server.get_media_outcomes())),
   ('owned_helpers',cleanup_helpers),
   ('dependency_after',lambda:save('dependency_after.json',facts())),
   ('processes_after',lambda:save('processes_after.json',inventory())),
   ('listeners_after',lambda:save('listeners_after.json',listeners())),
   ('credentials',cleanup_credentials)])
  save('supervisor_cleanup.json',{'passed':not errors,'errors':errors,'identity_guard_unchanged_fail_closed':True})
 return code if natural and not errors else 1
'''+s[b:]
(NEW/'supervisor.py').write_text(s,encoding='utf-8')
s=(NEW/'native_observer.py').read_text().replace("check('at_most_two_trials',trial_count<=2,trial_count)","check('at_most_one_trial',trial_count<=1,trial_count)")
(NEW/'native_observer.py').write_text(s,encoding='utf-8')
recipe=json.loads((OLD/'recipe.json').read_text());recipe.update(schema='task32_reentry_v1',regular_production_count=17,proposed_output='docs/qa/evidence/TASK-0032/qa_cycle_18_reentry_v1',runtime_authorized=False,script='browser_steps.md',helper_tests='Focused cleanup fail-closed/independent-finalization and finite console sanitizer fixtures only; no production suites')
recipe['bounds']['max_trials']=1;recipe['loss_seams'].pop('control');recipe['phases']={'A':'Zero-trial generation1 stopped EXIT -> generation2 re-entry. Known error: capture existing finite diagnostic, stop/seal for same-cycle repair; new error/fatal stops whole work.','B':'Only if A succeeds under combined Root admission: one running EXIT/ABORT trial; third generation aborted reconnect; final stopped native profile loss. No repaired-cause claim from non-reproduction.'}
profile=json.loads((E/'qa_cycle_17_browser_residual_v1_resume2/dependency_after.json').read_text())['profile'];recipe['profile']=profile
(NEW/'current_profile.json').write_text(json.dumps(profile,indent=2)+'\n');(NEW/'recipe.json').write_text(json.dumps(recipe,indent=2)+'\n')
diff=''
for name in ('supervisor.py','native_observer.py'):
 diff+=''.join(difflib.unified_diff((OLD/name).read_text().splitlines(True),(NEW/name).read_text().splitlines(True),fromfile='frozen_B1_v2/'+name,tofile='reentry_v1/'+name))
(NEW/'scoped.diff').write_text(diff)
print('Prepared new evidence-only helpers; no tests/runtime executed.')
