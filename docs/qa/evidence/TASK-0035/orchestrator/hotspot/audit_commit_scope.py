"""Inventory only Task8 source/evidence; no index writes and no secret contents printed."""
from pathlib import Path
import hashlib,json,re
root=Path.cwd()
files=set()
for name in ['tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_lan.py','tools/xr_demo_hotspot.py','tools/xr_demo_kit_bootstrap.py','tools/build_xr_demo_exe.py',
             'tests/test_xr_demo_launcher.py','tests/test_xr_demo_lan.py','tests/test_xr_demo_hotspot.py','tests/test_xr_demo_packaging.py','docs/XR_DEMO_EXE.md',
             'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md','docs/tasks/active/TASK-0034-xr-task-08-dynamic-lan.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md',
             'tools/.gitattributes','tests/.gitattributes','docs/.gitattributes','docs/tasks/active/.gitattributes','docs/qa/evidence/.gitattributes']:
    if (root/name).is_file():files.add(name)
excluded=[]
for task in ['TASK-0033','TASK-0034','TASK-0035']:
    for path in (root/'docs/qa/evidence'/task).rglob('*'):
        if not path.is_file():continue
        name=path.relative_to(root).as_posix()
        if path.suffix.lower() in {'.index','.nul','.pyc','.bin','.exe','.pem','.key'} or '__pycache__' in path.parts:
            excluded.append(name)
        else:files.add(name)
alerts=[];inventory=[]
for name in sorted(files):
    raw=(root/name).read_bytes()
    if len(raw)>20*1024*1024:alerts.append(dict(path=name,reason='large_file'))
    if re.search(rb'-----BEGIN (?:RSA |EC |ENCRYPTED )?PRIVATE KEY-----',raw):alerts.append(dict(path=name,reason='private_key_marker'))
    if re.search(rb'"(?:grant|enrollment_proof|password|access_token)"\s*:\s*"[A-Za-z0-9_\-]{24,}"',raw):alerts.append(dict(path=name,reason='credential_literal_candidate'))
    inventory.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
record=dict(inventory=inventory,excluded_local_preserved=sorted(excluded),alerts=alerts,total_bytes=sum(x['bytes'] for x in inventory),count=len(inventory))
out=root/'build/xr-demo/task35-commit-audit.json';out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(count=record['count'],bytes=record['total_bytes'],alerts=alerts,excluded_count=len(excluded),receipt=str(out))))
