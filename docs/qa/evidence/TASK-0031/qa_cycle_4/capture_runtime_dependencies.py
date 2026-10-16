"""Read-only runtime dependency facts for independently reusable current-task QA."""
import hashlib,json,sys,subprocess,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from tools import launch_kit1103 as kit
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[Path(sys.executable),Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'),Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js'),Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/package.json'),Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kit.exe'),Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe')]
known=json.loads((ROOT/'docs/qa/evidence/TASK-0029/research/wss-r3/installed-findings.json').read_text())['files']
for row in known:
 p=Path(row['path'])
 if 'websockets' in str(p) or 'pip_archive' in str(p):
  assert sha(p)==row['sha256'];paths.append(p)
profile=kit.inspect_profile();pp=Path(profile['path'])
paths+=list(pp.glob('data/Kit/*/*/user.config.json'))
def leaves(value,prefix=''):
 if type(value) is dict:
  out={}
  for key,item in value.items():out.update(leaves(item,prefix+'/'+str(key)))
  return out
 return {prefix:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()}
profile_leaf_digests={str(p):leaves(json.loads(p.read_text(encoding='utf-8-sig'))) for p in paths if p.name=='user.config.json'}
facts={'profile_setting_value_digests':profile_leaf_digests,'python_version':platform.python_version(),'node_version':subprocess.check_output([str(paths[1]),'--version'],text=True).strip(),'kit_build':kit.load_provenance()['kit_build'],'profile_admission':profile,'files':{str(p):{'sha256':sha(p),'bytes':p.stat().st_size} for p in paths},'policy':'Stable inputs only; exclude logs, caches, session IDs, certificates/grants, per-run output. Private configuration is represented by frozen QA runner recipe and explicit source fixture hashes. Fresh credentials required on every new native run.'}
target=HERE/(sys.argv[1] if len(sys.argv)>1 else 'runtime_dependency_facts.json');assert not target.exists();target.write_text(json.dumps(facts,indent=2)+'\n');print(json.dumps({'saved':str(target),'files':len(paths)}))
