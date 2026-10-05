"""One approved public layer query after actual output; no retry or controls."""
from datetime import datetime,timezone
from pathlib import Path
import json,re,subprocess,time
CLI='C:/Users/Dhru/.metavr/bin/metavr.exe'
def collect_layer(out):
    out=Path(out);start=time.monotonic();r={'utc_begin':datetime.now(timezone.utc).isoformat(),'status':'NOT_CAPTURED','attempt_count':0}
    try:
        ready=json.loads((out/'native_display_ready.json').read_text());identity=json.loads((out/'meta_device_identity.json').read_text())
        actual=ready['actual'];status=actual['adapter']
        if actual['display_enabled'] is not True or not status['output_confirmed'] or status['calibration_count']!=1:
            raise RuntimeError('Actual output confirmation not established')
        endpoint=identity.get('selected_endpoint')
        if not identity.get('verified') or re.fullmatch(r'(?:\[::1\]|127\.0\.0\.1|localhost):[0-9]{1,5}',endpoint or '') is None:
            raise RuntimeError('Verified sole current runtime endpoint unavailable')
        if time.monotonic()+6>ready['activation_request']['monotonic']+43:
            raise TimeoutError('Insufficient unchanged active bound for layer query')
        argv=[CLI,'xrsim','--runtime-addr',endpoint,'--format','json','--timeout','5','layer','list']
        r.update(argv=argv,attempt_count=1,native_session=actual['session_handle'],selected_endpoint=endpoint)
        p=subprocess.run(argv,capture_output=True,text=True,timeout=6,creationflags=subprocess.CREATE_NO_WINDOW)
        r.update(exit=p.returncode,stdout=p.stdout,stderr=p.stderr,status='CAPTURED' if p.returncode==0 else 'NOT_CAPTURED')
        if p.returncode==0:r['data']=json.loads(p.stdout)
    except Exception as exc:
        r['error']={'type':type(exc).__name__,'message':str(exc)}
        if isinstance(exc,subprocess.TimeoutExpired):
            r['error']['partial_stdout']=exc.stdout.decode(errors='replace') if isinstance(exc.stdout,bytes) else exc.stdout
            r['error']['partial_stderr']=exc.stderr.decode(errors='replace') if isinstance(exc.stderr,bytes) else exc.stderr
    finally:
        r.update(duration=time.monotonic()-start,utc_end=datetime.now(timezone.utc).isoformat(),no_retry=True)
        (out/'meta_layer_observation.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
