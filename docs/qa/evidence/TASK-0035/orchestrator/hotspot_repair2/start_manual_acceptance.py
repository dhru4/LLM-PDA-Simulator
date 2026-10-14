"""Open the QA-passed demo for the researcher's browser acceptance, without trial authority."""
from pathlib import Path
import hashlib,http.client,json,os,ssl,subprocess,time
import psutil
root=Path.cwd();out=Path(__file__).resolve().parent
expected='992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447'
qa=json.loads((root/'docs/qa/evidence/TASK-0035/qa_hotspot_repair2/final_verdict.json').read_text())
assert qa['verdict']=='PASS' and qa['exe_sha256']==expected
exe=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
assert hashlib.sha256(exe.read_bytes()).hexdigest()==expected
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
assert not (private/'runs/launcher.lease.json').exists()
assert all((p.info['name'] or '').casefold() not in {'kit.exe','llm-pda-xr-demo.exe'} for p in psutil.process_iter(['name']))
profile=json.loads((private/'launcher.profile.json').read_text())
assert profile['network_mode']=='windows_mobile_hotspot'
receipt=private/('manual-acceptance-'+str(time.time_ns())+'.json')
env=dict(os.environ);env.update(TMP=str(private/'test-temp'),TEMP=str(private/'test-temp'))
proc=subprocess.Popen([str(exe),'--diagnostic-output',str(receipt)],cwd=private/'test-temp',env=env)
record=dict(exe_sha256=expected,bootstrap_pid=proc.pid,manual_acceptance_pending=True,trial_started=False,qa_verdict='PASS',ready=False)
deadline=time.monotonic()+205
try:
    while time.monotonic()<deadline:
        assert proc.poll() is None,'launcher exited'
        try:events=json.loads(receipt.read_text())['events']
        except (FileNotFoundError,json.JSONDecodeError):events=[]
        errors=[e for e in events if e['state']=='error']
        if errors:
            record['error_codes']=[e['facts']['code'] for e in errors]
            raise RuntimeError('launcher error')
        waiting=[e for e in events if e['state']=='waiting']
        if waiting:
            from urllib.parse import urlsplit
            info=waiting[-1]['facts'];url=info['url'];parsed=urlsplit(url)
            tls=ssl.create_default_context(cafile=profile['ca_certificate'])
            connection=http.client.HTTPSConnection(parsed.hostname,parsed.port,context=tls,timeout=5)
            try:
                connection.request('GET',parsed.path)
                response=connection.getresponse();assert response.status==200 and response.read()
            finally:connection.close()
            record.update(ready=True,participant_url=url,expires_at=info['expires_at'],https_status=200)
            break
        time.sleep(.2)
    else:raise RuntimeError('readiness deadline')
finally:
    # Public summary only. No enrollment proof is read or consumed.
    target=root/'build/xr-demo/manual-acceptance-receipt.json'
    target.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    print(json.dumps(record),flush=True)
