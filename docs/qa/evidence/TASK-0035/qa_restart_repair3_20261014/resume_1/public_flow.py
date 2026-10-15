"""QA-only public-route instrumentation. Never serialize bodies or credentials."""
import json,re,secrets,traceback
from pathlib import Path
class PublicFlow:
    def __init__(self,protocol,request,connect,tls,origin,proof,record,save):
        self.protocol,self.request,self.connect,self.tls,self.origin=protocol,request,connect,tls,origin
        self.proof=proof;self.record=record;self.save=save;self.phase='created';self.ws=None
        self.secret_values=[proof];self.sid=None;self.sequence=0;self.bootstrap=None
        record['public_checkpoints']=[]
    def checkpoint(self,phase,**facts):
        self.phase=phase;self.record['public_checkpoints'].append({'phase':phase,**facts});self.save()
    def expect(self,condition,label):
        if not condition:
            self.record['failed_assertion']=label;self.save();raise AssertionError(label)
    def status_summary(self,value):
        self.protocol.safe_status(value,version=4)
        fields=self.protocol.FLAGS|{'prepareAllowed','preparing'}
        return {**{k:value[k] for k in sorted(fields)},'reason':value['reason']}
    def command(self,kind,payload):
        self.checkpoint(kind+'_send')
        self.sequence+=1;rid=secrets.token_hex(16)
        wire=json.dumps(dict(version=4,type=kind,client_id=self.bootstrap['clientId'],session_id=self.sid,request_id=rid,sequence=self.sequence,payload=payload),separators=(',',':'))
        self.protocol.decode(wire,server=False,version=4)
        self.ws.send(wire);self.checkpoint(kind+'_receive')
        # Original Dispatcher sends correlated result OR error. Observe the
        # actual type/correlation first; do not guess result or skip other frames.
        reply=self.protocol.decode(self.ws.recv(timeout=5),server=True,version=4)
        summary={'envelope_type':reply.type,'request_correlated':reply.request_id==rid,'client_correlated':reply.client_id==self.bootstrap['clientId'],'session_correlated':self.sid is None or reply.session_id==self.sid}
        if 'status' in reply.payload:summary['status']=self.status_summary(reply.payload['status'])
        if 'entries' in reply.payload:summary['catalog_count']=len(reply.payload['entries'])
        if reply.type=='error':summary['error_code']=reply.payload['code']
        self.checkpoint(kind+'_response',**summary)
        self.expect(summary['request_correlated'] and summary['client_correlated'] and summary['session_correlated'],kind+'_correlation')
        self.expect(reply.type=='result',kind+'_accepted_result')
        if self.sid is None:self.sid=reply.session_id
        return reply.payload
    def run(self):
        self.checkpoint('enrollment_request')
        code,headers,_=self.request('/participant/enroll','POST',json.dumps({'proof':self.proof}))
        self.checkpoint('enrollment_response',http_status=code);self.expect(code==303,'enrollment_HTTP303')
        self.checkpoint('cookie_validation')
        header=headers.get('Set-Cookie','');cookie=header.split(';',1)[0]
        attrs={x.strip().lower() for x in header.split(';')[1:]}
        shape='=' in cookie and re.fullmatch(r'[A-Za-z0-9_-]{43}',cookie.split('=',1)[1]) is not None
        self.checkpoint('cookie_facts',cookie_present=bool(cookie),secure='secure' in attrs,http_only='httponly' in attrs,shape_valid=shape)
        self.expect(shape and 'secure' in attrs and 'httponly' in attrs,'secure_httpOnly_cookie')
        self.secret_values.append(cookie.split('=',1)[1])
        self.checkpoint('bootstrap_request')
        code,_,body=self.request('/participant/bootstrap','POST','{}',cookie)
        self.checkpoint('bootstrap_response',http_status=code);self.expect(code==200,'bootstrap_HTTP200')
        value=json.loads(body)
        self.checkpoint('bootstrap_validation')
        self.expect(type(value) is dict and set(value)=={'endpoint','clientId','grant','media','development_enabled'},'bootstrap_exact_schema')
        self.expect(value['endpoint']=='wss://'+self.origin.removeprefix('https://').rsplit(':',1)[0]+':19443/xr-control','bootstrap_current_endpoint')
        self.expect(type(value['grant']) is str and re.fullmatch(r'[A-Za-z0-9_-]{43}',value['grant']) is not None,'bootstrap_grant_shape')
        self.bootstrap=value;self.secret_values.append(value['grant'])
        self.checkpoint('websocket_connect')
        self.ws=self.connect(value['endpoint'],ssl_context=self.tls,origin=self.origin,subprotocols=['llmpda.xr.control.v4'],open_timeout=5,close_timeout=3,compression=None)
        self.checkpoint('websocket_upgrade',subprotocol_matches=self.ws.subprotocol=='llmpda.xr.control.v4')
        self.expect(self.ws.subprotocol=='llmpda.xr.control.v4','v4_subprotocol')
        hello=self.command('hello',{'grant':value['grant'],'client_nonce':secrets.token_hex(16)})
        self.checkpoint('hello_validation',version_matches=hello.get('version')==4);self.expect(hello.get('version')==4,'hello_v4')
        status=self.command('status',{})['status'];summary=self.status_summary(status)
        self.checkpoint('status_validation',status=summary)
        self.expect(summary['connected'] and not summary['running'] and not summary['startAllowed'],'connected_without_trial')
        catalog=self.command('catalog',{'cursor':0})
        self.checkpoint('catalog_validation',catalog_count=len(catalog['entries']))
        # The actual original catalog contract permits zero through two entries.
        # Record the observed count; no trial selection or invented minimum.
        self.expect(0<=len(catalog['entries'])<=2,'catalog_contract_count')
        self.checkpoint('public_complete')
        return {'enroll_http':303,'bootstrap_http':200,'protocol':4,'accepted_hello':True,'status':summary,'catalog_count':len(catalog['entries']),'commands_sent':['hello','status','catalog'],'credential_source':'normal public enrollment cookie/bootstrap only'}
    def failure(self,exc):
        return {'phase':self.phase,'exception_type':type(exc).__name__,'assertion':self.record.get('failed_assertion'),'traceback':[{'basename':Path(f.filename).name,'function':f.name,'line':f.lineno} for f in traceback.extract_tb(exc.__traceback__)[-6:]]}
