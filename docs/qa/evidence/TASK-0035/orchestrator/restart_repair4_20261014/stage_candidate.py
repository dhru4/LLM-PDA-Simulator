"""Exact current-task staging after independent cycle4 PASS; no commit or push."""
from pathlib import Path
import hashlib,json,re,subprocess
root=Path.cwd();git=lambda *args:subprocess.check_output(['git',*args])
parent='e3a8cf46954c83e4850311e64327fd55605ca451'
expected='32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4'
assert git('branch','--show-current').decode().strip()=='codex/xr-task-08-demo-exe'
assert git('rev-parse','HEAD').decode().strip()==parent
assert git('rev-parse','main').decode().strip()=='ed505ed37ea917c95188d1f9576020e803150406'
assert not git('diff','--cached','--name-only').strip(),'Unrelated staged changes'
qa=json.loads((root/'docs/qa/evidence/TASK-0035/qa_restart_repair4_20261014/final_verdict.json').read_text(encoding='utf8'))
assert qa.get('verdict')=='PASS' and qa.get('exe_sha256')==expected
assert hashlib.sha256(Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe').read_bytes()).hexdigest()==expected
names={'tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','docs/XR_DEMO_EXE.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'}
base=root/'docs/qa/evidence/TASK-0035'
areas=['orchestrator/restart_reliability_20261014','orchestrator/restart_repair4_20261014',
    'implementation/restart_inspection_20261014','implementation/restart_repair1_20261014',
    'implementation/restart_repair4_inspection_20261014','implementation/restart_repair4_20261014',
    'qa_restart_baseline_20261014','qa_restart_repair3_20261014','qa_restart_repair4_20261014',
    'research/restart_reliability_20261014','research/restart_repair4_20261014']
for area in areas:
    for path in (base/area).rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts and path.suffix not in {'.pyc','.pyo'}:
            names.add(path.relative_to(root).as_posix())
for name in ['restart_reliability_20261014.md','restart_reliability_20261014_shutdown_trace.md','restart_reliability_20261014_repair_design.md']:
    names.add((base/'research'/name).relative_to(root).as_posix())
inventory=[];blobs={};alerts=[]
for name in sorted(names):
    path=(root/name).resolve();assert path.is_relative_to(root)
    raw=path.read_bytes()
    if path.suffix.lower() in {'.exe','.pfx','.pem','.key','.dll','.zip'}:alerts.append(name+':unexpected binary/private extension')
    if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40}',raw):alerts.append(name+':private key material')
    if re.search(rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b',raw):alerts.append(name+':credential pattern')
    blobs[name]=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    inventory.append(dict(path=name,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
assert not alerts,alerts
audit=dict(inventory=inventory,alerts=alerts,files=len(inventory),total_bytes=sum(row['bytes'] for row in inventory),qa_exe_sha256=expected,parent=parent)
build=root/'build/xr-demo';build.mkdir(parents=True,exist_ok=True)
audit_path=build/'task35-repair4-commit-audit.json'
with audit_path.open('x',encoding='utf8') as stream:stream.write(json.dumps(audit,indent=2)+'\n')
pathspec=build/'task35-repair4-stage-paths.nul'
with pathspec.open('xb') as stream:stream.write(b'\0'.join(n.encode() for n in sorted(names))+b'\0')
subprocess.run(['git','add','--force','--pathspec-from-file='+str(pathspec),'--pathspec-file-nul'],check=True)
actual=set(filter(None,git('diff','--cached','--name-only','-z').decode().split('\0')))
assert actual==names,sorted(actual^names)
indexed={}
for item in git('ls-files','--stage','-z').split(b'\0'):
    if not item:continue
    meta,path=item.split(b'\t',1);name=path.decode()
    if name in names:
        _,oid,stage=meta.decode().split();assert stage=='0';indexed[name]=oid
assert indexed==blobs,[name for name in names if indexed.get(name)!=blobs[name]]
print(json.dumps(dict(staged_files=len(names),raw_bytes_verified=True,secret_scan_alerts=0,audit=str(audit_path),bytes=audit['total_bytes'],qa_exe_sha256=expected,unrelated_paths_staged=False)))
