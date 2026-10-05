"""Two approved bounded public info reads, then evidence-only ordinary stop signal."""
import json,subprocess,time
from pathlib import Path
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent/'runs/20261004T012952929030Z-49bc9b47502140deb68d91494f042372'
cli='C:/Users/Dhru/.metavr/bin/metavr.exe'
endpoint=json.loads((OUT/'meta_device_identity.json').read_text())['selected_endpoint']
records=[]
try:
    for label,extra in [('frontend_discovery',[]),('direct_current_runtime',['--runtime-addr',endpoint])]:
        argv=[cli,'xrsim',*extra,'--format','json','--timeout','3','runtime','info']
        record={'label':label,'argv':argv,'utc_begin':datetime.now(timezone.utc).isoformat()};begin=time.monotonic()
        try:
            p=subprocess.run(argv,capture_output=True,text=True,timeout=6,creationflags=subprocess.CREATE_NO_WINDOW)
            record.update(exit=p.returncode,stdout=p.stdout,stderr=p.stderr)
            if p.returncode==0:
                try:record['data']=json.loads(p.stdout)
                except ValueError:record['schema']='UNKNOWN_NON_JSON'
        except subprocess.TimeoutExpired as e:record.update(status='UNKNOWN_TIMEOUT',stdout=str(e.stdout),stderr=str(e.stderr))
        record.update(seconds=time.monotonic()-begin,utc_end=datetime.now(timezone.utc).isoformat());records.append(record)
        (OUT/'public_frontend_runtime_info.json').write_text(json.dumps(records,indent=2))
finally:
    (OUT/'external_stop.json').write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'reason':'Root directed normal stop: native output present but current elevated owner frontend waiting; no supported CLI attach setter, no manual keys sent','head_keys_sent':0}))
print(json.dumps(records))
