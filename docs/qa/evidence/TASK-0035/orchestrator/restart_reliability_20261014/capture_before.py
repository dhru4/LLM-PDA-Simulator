from pathlib import Path
import hashlib,json,subprocess,time
import psutil
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
assert head=='e3a8cf46954c83e4850311e64327fd55605ca451'
paths=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
manifest='docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
protected={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in paths if name and name!=manifest}
sources={}
for name in ('tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py','tools/xr_demo_hotspot.py','tools/xr_demo_lan.py','tools/build_xr_demo_exe.py','tests/test_xr_demo_launcher.py','tests/test_xr_demo_packaging.py','tests/test_xr_demo_hotspot.py','tests/test_xr_demo_lan.py','docs/XR_DEMO_EXE.md'):
    raw=(root/name).read_bytes();sources[name]=hashlib.sha256(raw).hexdigest()
    dest=out/'before'/name;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as stream:stream.write(raw)
record=dict(head=head,main=subprocess.check_output(['git','rev-parse','main'],text=True).strip(),protected_files=protected,before_sources=sources)
target=external/'task35-restart-reliability-20261014-preservation.json'
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(record,indent=2)+'\n')
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
processes=[]
for p in psutil.process_iter(['name','pid','ppid','create_time']):
    if (p.info['name'] or '').casefold() not in {'kit.exe','llm-pda-xr-demo.exe'}:continue
    row=dict(p.info)
    try:
        args=p.cmdline();row.update(qa_timer_present='--qa-stop-after-seconds' in args,diagnostic_present='--diagnostic-output' in args)
    except psutil.Error:row['arguments_unavailable']=True
    processes.append(row)
listeners=[dict(port=c.laddr.port,address=c.laddr.ip,pid=c.pid) for c in psutil.net_connections(kind='tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
snapshot=dict(observed_at=time.time(),processes=processes,listeners=listeners,current_lease_present=(private/'runs/launcher.lease.json').exists(),installed_exe_sha256=hashlib.sha256(Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe').read_bytes()).hexdigest())
for name in ('manual-acceptance-1792009756678664100.json',):
    data=json.loads((private/name).read_text())
    assert set(data)=={'gui','events'}
    allowed={'pid','url','desktop_only','expires_at','code','message','network_mode','selected_ip','selected_prefix'}
    assert all(set(e)=={'state','observed_at','facts'} and set(e['facts'])<=allowed for e in data['events'])
    with (out/name).open('xb') as stream:stream.write((private/name).read_bytes())
with (out/'host_before.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(snapshot,indent=2)+'\n')
receipt=dict(path=str(target),raw_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),protected_files=len(protected),source_count=len(sources),host=snapshot)
with (out/'preservation_authority.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
