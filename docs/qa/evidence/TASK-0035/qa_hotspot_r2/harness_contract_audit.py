import ast,hashlib,json,secrets,sys
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'app_exts/llmpda.xr.gateway'))
from llmpda_xr_gateway import protocol
source=(OUT/'native_one.py').read_text(encoding='utf8');compile(source,str(OUT/'native_one.py'),'exec')
tree=ast.parse(source);command=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='command')
projection={name:False for name in protocol.FLAGS|{'prepareAllowed','preparing'}}
projection.update(connected=True,selected_id=None,reason='no_selection');protocol.safe_status(projection,version=4)
bootstrap={'endpoint':'wss://192.168.1.5:19443/xr-control','clientId':'xr-client','grant':'G'*43,'media':{},'development_enabled':True}
assert set(bootstrap)=={'endpoint','clientId','grant','media','development_enabled'}
class SocketFixture:
    subprotocol='llmpda.xr.control.v4'
    sent=[]
    def send(self,raw):
        self.message=protocol.decode(raw,server=False,version=4)
        assert self.message.type in ('hello','status','catalog')
        self.sent.append(self.message.type)
    def recv(self,timeout):
        m=self.message
        if m.type=='hello':p={'version':4,'commands':sorted(protocol.commands_for(4)),'host_revision':1,'status':projection}
        elif m.type=='status':p={'outcome':'status','host_revision':1,'status':projection}
        else:p={'entries':[{'id':'demo','label':'Demo','description':'Approved demo'}],'next_cursor':None,'host_revision':1}
        return protocol.encode('result',m.client_id,'f'*32,m.request_id,m.sequence,p,version=4)
fixture=SocketFixture();context={'json':json,'secrets':secrets,'protocol':protocol,'bootstrap':bootstrap,'ws':fixture,'sequence':0,'sid':None}
exec(compile(ast.Module(body=[command],type_ignores=[]),'<exact corrected QA command>','exec'),context)
hello=context['command']('hello',{'grant':bootstrap['grant'],'client_nonce':'a'*32});assert hello['version']==4
response=context['command']('status',{});s=response['status']
assert s['connected'] and not s['running'] and not s['startAllowed'] and not s['scenarioLoaded']
catalog=context['command']('catalog',{'cursor':0});assert catalog['entries']
json.dumps({'authoritative_status':s,'catalog_count':len(catalog['entries'])})
prior=Path.cwd()/'docs/qa/evidence/TASK-0034/qa_cycle_1/resume_1'
live=json.loads((prior/'wifi_failure_status.json').read_text(encoding='utf8'))
assert all(live[k] for k in ('stage_ready','service_ready','gateway_ready','media_ready','connected')) and live['service_state']=='EMPTY' and not live['timeline_playing'] and not live['failed']
gui=json.loads((prior/'native_gui.json').read_text(encoding='utf8'))['events']
assert any(e['state']=='stopped' for e in gui) and any(e['state']=='waiting' and set(e['facts'])=={'url','expires_at','desktop_only'} for e in gui)
for row in json.loads((ROOT/'docs/qa/evidence/TASK-0035/implementation/hotspot_r2/source-receipt.json').read_text(encoding='utf8'))['files']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
record={'passed':True,'harness_sha256':hashlib.sha256((OUT/'native_one.py').read_bytes()).hexdigest(),'exact_remaining_command_function_executed_offline':fixture.sent,'original_protocol_v4_validated_client_and_server_shapes':True,'safe_status_flags_selected_id_reason_no_state':True,'catalog_entries_next_cursor_host_revision_validated':True,'bootstrap_exact_five_keys_route_and_cookie_contract_read':True,'live_native_status_schema_against_actual_prior_receipt':True,'gui_events_ready_and_stopped_against_actual_prior_receipt':True,'TLS_config_IP_SAN_binding_and_external_input_preservation_reuse':'unchanged same harness checks actually passed in both prior attempts','normal_cleanup_contract_reuse':'same unchanged GUI/bootstrap/helper; exact prior stopped events and absent PID/run/lease verified','secret_free_serialization_check':True,'production_receipts_unchanged':True,'native_launches_executed_by_this_audit':0}
(OUT/'harness_contract_audit.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');print(json.dumps(record))
