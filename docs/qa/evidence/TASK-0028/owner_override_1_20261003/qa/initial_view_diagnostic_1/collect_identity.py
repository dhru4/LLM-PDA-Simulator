"""One supported public connected-runtime identity query, no controls."""
from datetime import datetime, timezone
from pathlib import Path
import json,subprocess,time
CLI='C:/Users/Dhru/.metavr/bin/metavr.exe'
def collect_identity(out):
    out=Path(out);start=time.monotonic();argv=[CLI,'xrsim','runtime','status','--json','--timeout','3']
    result={'argv':argv,'utc_begin':datetime.now(timezone.utc).isoformat(),'expected_device':'Meta VR Glasses','verified':False}
    try:
        p=subprocess.run(argv,capture_output=True,text=True,timeout=8,creationflags=subprocess.CREATE_NO_WINDOW)
        result.update(exit=p.returncode,stdout=p.stdout,stderr=p.stderr)
        if p.returncode==0:
            data=json.loads(p.stdout);result['data']=data
            result['verified']=data.get('device',{}).get('name')=='Meta VR Glasses' and data.get('device_error') is None
    except Exception as exc:result['error']={'type':type(exc).__name__,'message':str(exc)}
    finally:
        result.update(duration=time.monotonic()-start,utc_end=datetime.now(timezone.utc).isoformat())
        (out/'meta_device_identity.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
