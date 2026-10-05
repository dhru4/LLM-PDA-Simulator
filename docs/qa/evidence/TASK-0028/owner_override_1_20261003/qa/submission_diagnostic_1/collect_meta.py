"""Bounded public Meta association and single compositor record after outputTrue."""
from datetime import datetime,timezone
import json
from pathlib import Path
import re
import subprocess
import time

CLI='C:/Users/Dhru/.metavr/bin/metavr.exe'
def collect(out):
    out=Path(out)
    ready=json.loads((out/'native_display_ready.json').read_text())
    actual=ready['actual']
    if actual['display_enabled'] is not True or actual['adapter']['calibration_count']!=1:
        raise RuntimeError('Public native output/calibration not established')
    deadline=ready['activation_request']['monotonic']+47
    records=[]
    def save():
        (out/'meta_evidence.json').write_text(json.dumps({'run_id':out.name,'native_ready':ready,'commands':records},indent=2),encoding='utf-8')
    def command(label,args,seconds=4):
        remaining=deadline-time.monotonic()
        if remaining<seconds: raise TimeoutError('Native active bound leaves insufficient command window')
        argv=[CLI,'xrsim',*args]
        before=time.monotonic()
        proc=subprocess.run(argv,capture_output=True,text=True,timeout=seconds,creationflags=subprocess.CREATE_NO_WINDOW)
        record={'label':label,'argv':argv,'utc':datetime.now(timezone.utc).isoformat(),'duration':time.monotonic()-before,'exit':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr}
        records.append(record);save()
        (out/(label+'.stdout')).write_text(proc.stdout,encoding='utf-8')
        (out/(label+'.stderr')).write_text(proc.stderr,encoding='utf-8')
        if proc.returncode!=0: raise RuntimeError('Public Meta command failed: '+label)
        try: record['json']=json.loads(proc.stdout);save()
        except json.JSONDecodeError: pass
        return record
    try:
        listing=command('meta_runtime_list',['--format','json','--timeout','3','runtime','list'])
        addresses=set()
        def walk(value):
            if isinstance(value,dict):
                for item in value.values():walk(item)
            elif isinstance(value,list):
                for item in value:walk(item)
            elif isinstance(value,str) and re.fullmatch(r'(?:https?://)?(?:127\.0\.0\.1|localhost|\[::1\]):[0-9]{1,5}',value):
                addresses.add(value)
        walk(listing.get('json'))
        if len(addresses)!=1: raise RuntimeError('Runtime endpoint unavailable or ambiguous: '+repr(sorted(addresses)))
        selected=next(iter(addresses))
        (out/'selected_runtime.json').write_text(json.dumps({'address':selected,'source':'Exact sole loopback endpoint returned by public runtime list JSON, correlated info/layers retained for independent review','run_id':out.name,'kit_native_session':actual['session_handle']},indent=2),encoding='utf-8')
        prefix=['--runtime-addr',selected,'--format','json','--timeout','3']
        command('meta_runtime_info',prefix+['runtime','info'])
        command('meta_runtime_status',prefix+['runtime','status'])
        command('meta_layer_list',prefix+['layer','list'])
        command('meta_record',prefix+['record','--output',str(out/'meta_compositor.mp4'),'--duration','10','--fps','30'],15)
        save()
    except Exception as exc:
        (out/'meta_collection_error.json').write_text(json.dumps({'type':type(exc).__name__,'message':str(exc),'utc':datetime.now(timezone.utc).isoformat(),'no_fallback':True},indent=2),encoding='utf-8')
    finally:
        (out/'external_stop.json').write_text(json.dumps({'reason':'Bounded Meta observation complete or failed; ordinary native stop','utc':datetime.now(timezone.utc).isoformat()}),encoding='utf-8')
