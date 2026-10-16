"""Independent QA-only fault probe; real Host/Dispatcher, offline service double."""
import json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[5];OUT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'tests'))
from test_xr_participant_projection import ready,wire,p,RuntimeState
from test_xr_gateway_protocol import Clock,GRANT
from llmpda_xr_gateway.session import Sessions
from llmpda_xr_gateway.dispatcher import Dispatcher
host,service,owner,context,policy=ready();clock=Clock();sessions=Sessions(GRANT,'xr-client',p.COMMANDS,clock=clock,protocol_version=2);dispatcher=Dispatcher(host,sessions,clock=clock)
generation=dispatcher.receive(wire('hello',dict(grant=GRANT,client_nonce='b'*32),sequence=1,session=None),upgraded_at=0);dispatcher.take_reply(generation)
assert host.participant_status(True,p.COMMANDS)['startAllowed']
attempts=[];canary='QA_PRIVATE_TRANSIENT_START_FAILURE C:/private/research.csv'
def failed_start(context):
 attempts.append('START');service.state=RuntimeState.FAULTED
 raise OSError(canary)
service.start=failed_start  # Test double only; never a native service or production edit.
request=wire('START',{'host_revision':host.revision},sequence=2,session=sessions.current.session_id,request='a'*32)
dispatcher.receive(request,generation);dispatcher.update();raw=dispatcher.take_reply(generation).wire;reply=p.decode(raw,server=True,version=2)
assert attempts==['START'] and reply.type=='error' and reply.request_id=='a'*32 and reply.payload['code']=='rejected'
assert set(reply.payload)=={'code','host_revision','status'} and set(reply.payload['status'])==set(p.FLAGS)|{'selected_id','reason'}
assert not reply.payload['status']['ready'] and not reply.payload['status']['startAllowed'] and not reply.payload['status']['running']
assert canary not in raw and 'C:/private' not in raw and 'FAULTED' not in raw and 'logger' not in raw
(OUT/'start_exception_probe.json').write_text(json.dumps({'passed':True,'provenance':'offline QA service double using actual RuntimeState and production Host/Dispatcher/Sessions/protocol; no native fault injection','service_attempts':attempts,'response':json.loads(raw),'false_started_result':False,'private_error_leak':False},indent=2))
print('PASS: post-admission START exception yields correlated safe rejection; offline fixture only')
