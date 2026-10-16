from pathlib import Path
import hashlib,json,shutil,subprocess,sys,time
root=Path.cwd();out=root/'docs/qa/evidence/TASK-0036/implementation';backup=out/'prebuild';backup.mkdir(exist_ok=True)
paths=['dist/llm_pda.simulator-0.8.0.zip','dist/xr-demo/LLM-PDA-XR-Demo.exe','dist/xr-demo/build-receipt.json']
rows=[]
for rel in paths:
 p=root/rel;target=backup/rel;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists(): raise RuntimeError('preservation destination already exists')
 shutil.copy2(p,target);rows.append({'path':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
(out/'prebuild-hashes.json').write_text(json.dumps(rows,indent=2)+'\n')
commands=[('validate-project',[sys.executable,'tools/validate_project.py']),('validate-usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest-full',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build-extension',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,command in commands:
 start=time.monotonic()
 with (out/(name+'.log')).open('w',encoding='utf-8') as log:
  result=subprocess.run(command,cwd=root,stdout=log,stderr=subprocess.STDOUT,timeout=600,check=False)
 row={'name':name,'command':command,'exit_code':result.returncode,'seconds':round(time.monotonic()-start,3)};results.append(row);print(json.dumps(row),flush=True)
 (out/'checks.json').write_text(json.dumps(results,indent=2)+'\n')
