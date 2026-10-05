"""Approved public CLI only, bounded correlated snapshots; no controls."""
from datetime import datetime,timezone
from pathlib import Path
import json,re,subprocess,time
CLI='C:/Users/Dhru/.metavr/bin/metavr.exe'
def collect_identity(out):
    out=Path(out);ready=json.loads((out/'native_identity_ready.json').read_text());wrapper=json.loads((out/'wrapper.json').read_text());deadline=ready['activation_request']['monotonic']+43;records=[]
    expected={'kit_pid':wrapper['kit_pid'],'kit_birth':[r['CreationDate'] for r in wrapper['process_history'] if r['ProcessId']==wrapper['kit_pid']],'native_session':ready['actual']['session_handle'],'run_id':out.name}
    def save(): (out/'meta_submission_observations.json').write_text(json.dumps({'expected':expected,'records':records},indent=2),encoding='utf-8')
    def command(label,args):
        if time.monotonic()+6>=deadline:
            records.append({'label':label,'status':'NOT_EXECUTED: insufficient original active-bound time'});save();return None
        begin=time.monotonic();row={'label':label,'argv':[CLI,'xrsim','--json','--timeout','5',*args],'begin':begin,'utc_begin':datetime.now(timezone.utc).isoformat()}
        try:
            p=subprocess.run(row['argv'],capture_output=True,text=True,timeout=6,creationflags=subprocess.CREATE_NO_WINDOW);row.update(exit=p.returncode,stdout=p.stdout,stderr=p.stderr)
            if p.returncode==0:
                try:row['data']=json.loads(p.stdout)
                except json.JSONDecodeError as exc:row['schema_error']=str(exc)
        except Exception as exc:row['error']={'type':type(exc).__name__,'message':str(exc)}
        finally:row.update(end=time.monotonic(),utc_end=datetime.now(timezone.utc).isoformat());records.append(row);save()
        return row
    try:
        listing=command('runtime_list',['runtime','list']);addresses={}
        def endpoints(value,path='$'):
            if isinstance(value,dict):
                for key,item in value.items():endpoints(item,path+'.'+key)
            elif isinstance(value,list):
                for i,item in enumerate(value[:16]):endpoints(item,path+'['+str(i)+']')
            elif isinstance(value,str) and re.fullmatch(r'(?:https?://)?(?:127\.0\.0\.1|localhost|\[::1\]):[0-9]{1,5}',value):addresses.setdefault(value,[]).append(path)
        if listing is not None:endpoints(listing.get('data'))
        if len(addresses)!=1:
            (out/'meta_cli_correlation.json').write_text(json.dumps({'expected':expected,'status':'NOT_CORRELATED: no sole public loopback endpoint','addresses':addresses,'no_guess':True},indent=2),encoding='utf-8');return
        selected=next(iter(addresses));prefix=['--runtime-addr',selected]
        correlation={'expected':expected,'endpoint':selected,'endpoint_json_paths':addresses[selected],'status':'SOLE_ENDPOINT_TIME_SESSION_CORRELATED; exact public reported Kit birth/PID may be NOT_EXPOSED'}
        info=command('runtime_info',prefix+['runtime','info']);correlation['raw_runtime_info']=info
        (out/'meta_cli_correlation.json').write_text(json.dumps(correlation,indent=2),encoding='utf-8')
        s1=command('runtime_status_1',prefix+['runtime','status']);l1=command('layer_list_1',prefix+['layer','list']);first_end=time.monotonic()
        if s1 and s1.get('exit')==0:
            data=s1.get('data',{});identity={'verified':isinstance(data,dict) and data.get('device',{}).get('name')=='Meta VR Glasses' and data.get('device_error') is None,'data':data,'argv':s1['argv'],'utc_begin':s1['utc_begin'],'utc_end':s1['utc_end'],'exit':s1['exit'],'stdout':s1['stdout'],'stderr':s1['stderr']};(out/'meta_device_identity.json').write_text(json.dumps(identity,indent=2),encoding='utf-8')
        target=first_end+6
        if target+12>=deadline:return
        while time.monotonic()<target:time.sleep(min(.1,target-time.monotonic()))
        s2=command('runtime_status_2',prefix+['runtime','status']);l2=command('layer_list_2',prefix+['layer','list'])
        (out/'meta_snapshot_timing.json').write_text(json.dumps({'first_pair_complete':first_end,'second_status_begin':s2.get('begin') if s2 else None,'separation':s2['begin']-first_end if s2 and 'begin' in s2 else None,'requested_seconds':[5,10],'actual_fields_only':True},indent=2),encoding='utf-8')
    finally:save();(out/'meta_cli_completed.json').write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat()}),encoding='utf-8')
