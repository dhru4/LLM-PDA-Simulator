import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'app_exts/llmpda.xr.gateway'))
from llmpda_xr_gateway import protocol
raw=json.dumps(dict(version=4,type='hello',client_id='xr-client',session_id=None,request_id='a'*32,sequence=1,payload={'grant':'G'*43,'client_nonce':'b'*32}),separators=(',',':'))
assert protocol.decode(raw,server=False,version=4).type=='hello'
try:protocol.encode('hello','xr-client',None,'a'*32,1,{'grant':'G'*43,'client_nonce':'b'*32},version=4)
except protocol.ProtocolError:pass
else:raise AssertionError('server encoder unexpectedly accepted outgoing client hello')
print('QA TEST_ERROR reproduced; corrected client envelope validates with exact original protocol')
