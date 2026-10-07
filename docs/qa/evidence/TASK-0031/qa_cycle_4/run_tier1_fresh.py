"""Close the recorded offline binary-provenance gap; no native run."""
import hashlib,json,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[5];HERE=pathlib.Path(__file__).resolve().parent
NODE='C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
def write(name,value):
 p=HERE/name;assert not p.exists();p.write_text(json.dumps(value,indent=2)+'\n')
subprocess.run([sys.executable,str(HERE/'capture_runtime_dependencies.py'),'tier1_runtime_before.json'],check=True)
commands=[('validate_project',[sys.executable,'tools/validate_project.py']),('validate_usd_paths',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest_full',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('javascript',[NODE,'--test','clients/xr_gateway/tests/gateway.test.mjs','clients/xr_gateway/tests/participant.test.mjs','clients/xr_gateway/tests/lifecycle.test.mjs']),('build_extension',[sys.executable,'tools/build_extension.py'])];rows=[]
for name,command in commands:
 begin=time.monotonic()
 with (HERE/(name+'.log')).open('xb') as log:r=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 rows.append({'name':name,'command':command,'exit_code':r.returncode,'seconds':time.monotonic()-begin,'log':name+'.log'});print(name,r.returncode,flush=True)
 if r.returncode:break
subprocess.run([sys.executable,str(HERE/'capture_runtime_dependencies.py'),'tier1_runtime_after.json'],check=True)
before=json.loads((HERE/'tier1_runtime_before.json').read_text());after=json.loads((HERE/'tier1_runtime_after.json').read_text());assert before['files']==after['files']
source=json.loads((HERE/'source_checkpoint_before.json').read_text())['source'];assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v['sha256'] for p,v in source.items())
passed=len(rows)==5 and all(x['exit_code']==0 for x in rows);write('tier1_commands.json',{'result':'PASS' if passed else 'FAIL','results':rows,'runtime_files_before_after_equal':True,'source21_unchanged':True});sys.exit(0 if passed else 1)
