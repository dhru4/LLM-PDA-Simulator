import copy,hashlib,json,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=Path.cwd()
sys.path.insert(0,str(ROOT/'app_exts/llmpda.xr.gateway'))
from llmpda_xr_gateway import protocol as p
from public_flow import PublicFlow
STATUS={k:False for k in p.FLAGS|{'prepareAllowed','preparing'}};STATUS.update(connected=True,selected_id=None,reason='invalid_state')
results=[]
for case in ('happy','empty_catalog','enroll403','cookie_insecure','bootstrap403','bootstrap_shape','hello_error','uncorrelated','status_disconnected','status_running'):
    saved=[];record={}
    def save():saved.append(json.dumps(record))
    def request(path,method,body,cookie=None):
        if path.endswith('enroll'):return (403 if case=='enroll403' else 303),{'Set-Cookie':'enrollment='+'C'*43+'; HttpOnly'+('' if case=='cookie_insecure' else '; Secure')},b''
        return (403 if case=='bootstrap403' else 200),{},json.dumps({'endpoint':'wss://192.168.1.5:19443/xr-control','clientId':'xr-client','grant':'G'*43,'media':{},'development_enabled':True,**({'bad':True} if case=='bootstrap_shape' else {})}).encode()
    class Socket:
        subprotocol='llmpda.xr.control.v4'
        def send(self,raw):self.request=p.decode(raw,version=4)
        def recv(self,timeout):
            m=self.request;status=copy.deepcopy(STATUS)
            if case=='status_disconnected' and m.type=='status':status['connected']=False
            if case=='status_running' and m.type=='status':status['running']=True
            if m.type=='hello':value={'version':4,'commands':sorted(p.commands_for(4)),'host_revision':1,'status':status}
            elif m.type=='status':value={'outcome':'status','host_revision':1,'status':status}
            else:value={'entries':[] if case=='empty_catalog' else [{'id':'demo','label':'Demo'}],'next_cursor':None,'host_revision':1}
            kind='result'
            if case=='hello_error' and m.type=='hello':kind='error';value={'code':'not_ready','host_revision':1,'status':status}
            rid='0'*32 if case=='uncorrelated' else m.request_id
            return p.encode(kind,m.client_id,'f'*32,rid,m.sequence,value,version=4)
    flow=PublicFlow(p,request,lambda *a,**k:Socket(),None,'https://192.168.1.5:19444','P'*43,record,save)
    try:
        outcome=flow.run();assert case in ('happy','empty_catalog');results.append({'case':case,'passed':True,'observed':'valid accepted flow','catalog_count':outcome['catalog_count']})
    except AssertionError as exc:
        assert case not in ('happy','empty_catalog')
        failure=flow.failure(exc);assert failure['phase']!='created' and failure['traceback'][-1]['basename']=='public_flow.py'
        results.append({'case':case,'passed':True,'observed':'negative failed with finite phase/traceback','failure':failure})
    serialized=json.dumps(record)+json.dumps(results[-1])
    assert all(secret not in serialized for secret in ('P'*43,'G'*43,'C'*43,'xr-client','f'*32))
    assert all(k not in serialized for k in ('client_id','session_id','request_id','Set-Cookie','payload'))
(OUT/'public_flow_qualification.json').write_text(json.dumps({'passed':True,'public_helper_sha256':hashlib.sha256((OUT/'public_flow.py').read_bytes()).hexdigest(),'cases':results,'codec':'original v4 client/server decode/encode','guarantee':'observe result OR error/correlation before acceptance; no guessed next result or uncorrelated skip','catalog_semantics':'original codec permits0..2, recorded not assumed nonempty','native_launches':0},indent=2)+'\n',encoding='utf8')
print('Actual public helper happy/empty-catalog +8 negative cases qualified; finite failure phases/lines and no secret/session/client/header/body serialization')
