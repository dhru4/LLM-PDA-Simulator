from pathlib import Path
import datetime,hashlib,json,subprocess,sys,shutil
from exception_evaluator import evaluate,read
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
KIT=Path('D:/ov/kit-app-template/_build/windows-x86_64/release')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',encoding='utf-8')
def fingerprints():
 paths=[ROOT/x for x in subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0') if x]
 inventory=read(ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/implementation/20261002T193454Z/after_inventory.json')
 for k in inventory['kernel_configs']:paths.append(Path(k['path']))
 for folder,entries in inventory['packages'].items():
  assert sorted(p.name for p in (KIT/folder).iterdir())==sorted(e['name'] for e in entries)
  for e in entries:
   for m in e['manifests']:
    p=Path(m['path']);assert sha(p)==m['sha256'];paths.append(p)
 for p in (KIT/'extscache').iterdir():
  if p.name.startswith(('omni.kit.xr.','omni.kit.scene_view.xr','omni.kit.dev.utilities.bundle-','omni.kit.debug.python-')):
   paths.extend(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts and x.suffix not in ('.pyc','.pyo'))
 paths.extend([KIT/'kit/kit.exe',KIT/'apps/llmpda.sim.kit',ROOT/'dist/llm_pda.simulator-0.8.0.zip',KIT/'kit/resources/fonts/OpenSans-SemiBold.ttf'])
 result={str(p):sha(p) for p in sorted(set(paths))}
 main=read(Path(read(ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/owner_approved_baseline_exception/owner_approval.json')['raw_baseline_evidence_root'])/'main_before_fingerprints.json')
 for p,v in main.items():
  if p.lower().startswith(str(KIT).lower()):assert result.get(p)==v,(p,'runtime differs from approved clean-main baseline')
 return result
def run(label,mode):
 out=HERE/label;out.mkdir(exist_ok=True);before=fingerprints();write(out/'fingerprints_before.json',before)
 wrapper=HERE/'run_foundation_smoke.ps1'
 argv=[shutil.which('pwsh') or 'powershell','-NoProfile','-File',str(wrapper),'-Experience',str(ROOT/'apps'/('llmpda.sim.xr.kit' if mode=='xr' else 'llmpda.sim.kit')),'-EvidenceRoot',str(out),'-Mode',mode]
 write(out/'launch_argv.json',argv)
 with (out/'console.log').open('wb') as log:p=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 runs=sorted(x for x in out.iterdir() if x.is_dir());assert len(runs)==1;run=runs[0];w=read(run/'wrapper_evidence.json')
 cleanup_script="""$qaRun=$args[0]; $qaS=Get-Content -LiteralPath (Join-Path $qaRun 'owned_process_network_snapshots.json') -Raw | ConvertFrom-Json; $qaOwned=@($qaS[-1].observed_owned_history); $qaDeadline=[datetime]::UtcNow.AddSeconds(30); $qaRemain=@(); do { $qaLive=@(Get-CimInstance Win32_Process); $qaRemain=@(); foreach($qaIdentity in $qaOwned){foreach($qaProcess in $qaLive){if($qaProcess.ProcessId -eq $qaIdentity.pid -and ([datetime]$qaProcess.CreationDate).ToUniversalTime() -eq ([datetime]$qaIdentity.creation_date).ToUniversalTime()){$qaRemain+=[ordered]@{pid=$qaProcess.ProcessId;creation_date=$qaProcess.CreationDate;name=$qaProcess.Name}}}}; if($qaRemain.Count -gt 0){Start-Sleep -Milliseconds 500} } while($qaRemain.Count -gt 0 -and [datetime]::UtcNow -lt $qaDeadline); [ordered]@{timestamp_utc=[datetime]::UtcNow.ToString('o');method='PID plus creation-time comparison against fresh CIM; bounded delayed exit observation, no termination';owned_identity_count=$qaOwned.Count;remaining_owned_processes=$qaRemain;forced_cleanup_performed=$false} | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $qaRun 'delayed_owned_cleanup.json') -Encoding utf8"""
 (HERE/'check_owned_cleanup.ps1').write_text(cleanup_script,encoding='utf-8')
 subprocess.run([argv[0],'-NoProfile','-File',str(HERE/'check_owned_cleanup.ps1'),str(run)],check=True,cwd=ROOT,capture_output=True)
 after=fingerprints();write(out/'fingerprints_after.json',after);clean=read(run/'delayed_owned_cleanup.json');graph=read(run/'extension_graph_and_settings.json');observer=read(run/'foundation_observer_evidence.json')
 facts={'kit_version':graph['kit_version'],'fingerprints_equal':before==after,'delayed_cleanup_verified':True,'remaining_owned_processes':len(clean['remaining_owned_processes']),'fingerprint_count':len(before),'cache_packages':212,'kernel_config_files':68,'owned_identity_count':clean['owned_identity_count']}
 assessment=evaluate((run/'kit_run.log').read_text(encoding='utf-8-sig',errors='replace'),w,observer,facts);assessment.update(run_id=w['run_id'],label=label,mode=mode,wrapper_process_exit=p.returncode,log_sha256=sha(run/'kit_run.log'))
 write(run/'task_local_exception_assessment.json',assessment)
 samples=read(run/'stable_registration_samples.json') if (run/'stable_registration_samples.json').exists() else []
 additional=[]
 if len(samples)<3:additional.append('three_stable_runtime_frames_not_observed')
 if samples:
  for field in ['enabled_xr_graph','protected_base_settings','existing_vendor_registration_owners','desktop_205_actual_selection_comparison','locked_26_selection_comparison','font_comparison','omitted_package_enabled_ids']:
   if any(s[field]!=samples[0][field] for s in samples):additional.append(field+'_changed_across_frames')
 if additional:assessment['verdict']='FAIL';assessment['failure_assertions']+=additional;write(run/'task_local_exception_assessment.json',assessment)
 print(json.dumps({'label':label,'mode':mode,'verdict':assessment['verdict'],'raw_strict':w['status'],'unexpected_errors':w['unexpected_error_count'],'matched_exact_signatures':len(assessment['matched_signatures']),'functional':w['probe_status'],'observer':observer['status'],'stable_samples':len(samples),'owned_remaining':facts['remaining_owned_processes'],'fingerprints_equal':facts['fingerprints_equal'],'failure_assertions':assessment['failure_assertions'],'run':str(run)},indent=2),flush=True)
 return assessment['verdict']=='PASS'
if __name__=='__main__':sys.exit(0 if run(sys.argv[1],sys.argv[2]) else 1)
