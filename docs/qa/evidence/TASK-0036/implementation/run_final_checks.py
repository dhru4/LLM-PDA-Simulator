from pathlib import Path
import json,os,subprocess,sys,time
root=Path.cwd();out=root/'docs/qa/evidence/TASK-0036/implementation'
scratch='C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
assert Path(scratch).is_dir()
env=dict(os.environ,TEMP=scratch,TMP=scratch)
checks=[('validate-project',[sys.executable,'tools/validate_project.py']),('validate-usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest-full',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build-extension',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,command in checks:
 start=time.monotonic()
 with (out/(name+'-final.log')).open('w',encoding='utf-8') as log:
  result=subprocess.run(command,cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600,check=False)
 row={'name':name,'command':command,'exit_code':result.returncode,'seconds':round(time.monotonic()-start,3)};results.append(row);print(json.dumps(row),flush=True)
 (out/'checks-final.json').write_text(json.dumps({'scratch':scratch,'checks':results},indent=2)+'\n',encoding='utf-8')
sys.exit(any(row['exit_code'] for row in results))
