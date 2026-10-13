"""Bounded Task7 HTTPS enrollment/static host and fixed CloudXR signaling proxy."""
import argparse
from collections import deque
import hashlib
import hmac
import json
import logging
import math
import os
from pathlib import Path
import secrets
import selectors
import socket
import ssl
import struct
import sys
import threading
import time
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
GATEWAY=ROOT/"app_exts/llmpda.xr.gateway"
if str(GATEWAY) not in sys.path: sys.path.insert(0,str(GATEWAY))
from llmpda_xr_gateway.protocol import GRANT, ID, commands_for, matches, safe_text
from llmpda_xr_gateway.host import Bundle
from llmpda_xr_gateway.participant import validate_catalog, context_matches, IDENTITY_KEYS
from llmpda_xr_gateway.session import Bucket

COOKIE="__Secure-llmpdaXR"
MEDIA_PATH="/participant/media/sign_in"
UPSTREAM=("127.0.0.1",49100)
MAX_ASSET=8*1024*1024
STATIC={"/participant/":("clients/xr_participant/index.html","text/html"),
        "/participant/enroll":("clients/xr_participant/enroll.html","text/html")}
for name in ("app.js","client.js","copy.js","enroll.js","interaction.js","media.js","panel.js"):
    STATIC["/participant/xr_participant/"+name]=("clients/xr_participant/"+name,"text/javascript")
STATIC["/participant/xr_participant/style.css"]=("clients/xr_participant/style.css","text/css")
for name in ("cloudxr.js","iwer.min.js"):
    STATIC["/participant/xr_participant/vendor/"+name]=("clients/xr_participant/vendor/"+name,"text/javascript")
for name in ("protocol.js","wss_transport.js"):
    STATIC["/participant/xr_gateway/"+name]=("clients/xr_gateway/"+name,"text/javascript")


class Rejected(Exception):
    pass


def strict_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise Rejected()
        result[key]=value
    return result


def authority(value):
    if type(value) is not str or not value or any(ord(c)<33 or ord(c)>126 for c in value):raise Rejected()
    parsed=urlsplit("wss://"+value)
    if not parsed.hostname or parsed.path or parsed.query or parsed.fragment or parsed.username or parsed.password:raise Rejected()
    if parsed.port is not None and not 1<=parsed.port<=65535:raise Rejected()
    return parsed


def private_json(path):
    location=Path(path)
    if not location.is_absolute(): raise Rejected()
    location=location.resolve()
    if location.is_relative_to(ROOT) or location.stat().st_size>1024*1024: raise Rejected()
    value=json.loads(location.read_text(encoding="utf-8"),object_pairs_hook=strict_object)
    if type(value) is not dict: raise Rejected()
    return value


def control_config(path, *, now=time.time):
    value=private_json(path)
    fields={"address","port","authority","origins","certificate","private_key","client_id","permissions",
            "grant","grant_expires_at","catalog","lan_approved","protocol_version"}
    if set(value)!=fields or type(value["protocol_version"]) is not int or value["protocol_version"]!=4: raise Rejected()
    if not matches(GRANT,value["grant"]) or not matches(ID,value["client_id"]): raise Rejected()
    if type(value["permissions"]) is not list or not set(value["permissions"])<=commands_for(4): raise Rejected()
    if len(set(value["permissions"]))!=len(value["permissions"]): raise Rejected()
    expiry=value["grant_expires_at"]
    if type(expiry) not in (int,float) or not math.isfinite(expiry) or not 0<expiry-now()<=900: raise Rejected()
    if type(value["port"]) is not int or not 1<=value["port"]<=65535 or type(value["lan_approved"]) is not bool: raise Rejected()
    if value["address"] not in {"127.0.0.1","::1"} and not value["lan_approved"]: raise Rejected()
    if type(value["catalog"]) is not list: raise Rejected()
    bundles=tuple(Bundle.from_local(x) for x in value["catalog"]);validate_catalog(bundles)
    for bundle in bundles:
        context=json.loads(bundle.context_json);condition=json.loads(bundle.condition_json)
        if bundle.runtime_mode!="VALIDATION" or bundle.warning_execution_mode!="PREPARED": raise Rejected()
        if not context_matches(context,tuple(context.get(k) for k in IDENTITY_KEYS),condition): raise Rejected()
    for name in ("certificate","private_key"):
        location=Path(value[name])
        if not location.is_absolute() or location.resolve().is_relative_to(ROOT) or not location.is_file(): raise Rejected()
    authority(value["authority"])
    if type(value['origins']) is not list or not value['origins'] or len(value['origins'])>8:raise Rejected()
    for item in value['origins']:
        if type(item) is not str or not item.startswith('https://'):raise Rejected()
        authority(item[8:])
    return value


def load_config(path, *, now=time.time):
    value=private_json(path)
    if set(value)!={"address","port","authority","origin","certificate","private_key","control_config",
                    "enrollment_proof","development_enabled","media","lan_approved"}: raise Rejected()
    control=control_config(value["control_config"],now=now)
    if type(value["port"]) is not int or not 1<=value["port"]<=65535: raise Rejected()
    if type(value["lan_approved"]) is not bool or (value["address"] not in {"127.0.0.1","::1"} and not value["lan_approved"]): raise Rejected()
    origin=urlsplit(value["origin"])
    authority(value['authority'])
    if origin.scheme!="https" or origin.netloc!=value["authority"] or not origin.hostname or origin.username or origin.password or origin.path or origin.query or origin.fragment: raise Rejected()
    if value["origin"] not in control["origins"] or not matches(GRANT,value["enrollment_proof"]): raise Rejected()
    if type(value["development_enabled"]) is not bool: raise Rejected()
    media=value["media"]
    limits={"perEyeWidth":(256,4096),"perEyeHeight":(256,4096),"deviceFrameRate":(30,120),"maxStreamingBitrateKbps":(1000,150000)}
    if type(media) is not dict or set(media)!=set(limits): raise Rejected()
    if any(type(media[k]) is not int or not lo<=media[k]<=hi for k,(lo,hi) in limits.items()): raise Rejected()
    if media["perEyeWidth"]%64 or media["perEyeHeight"]%64: raise Rejected()
    for key in ("certificate","private_key"):
        location=Path(value[key])
        if not location.is_absolute() or location.resolve().is_relative_to(ROOT) or not location.is_file(): raise Rejected()
    return value,control


def websocket_api():
    pinned=os.environ.get("XR_GATEWAY_WEBSOCKETS_PATH")
    if pinned and pinned not in sys.path:sys.path.insert(0,pinned)
    import websockets
    if websockets.__version__!="12.0": raise Rejected()
    from websockets.server import ServerProtocol
    from websockets.client import ClientProtocol
    from websockets.uri import parse_uri
    logger=logging.Logger("llmpda.participant.silent",logging.CRITICAL+1)
    logger.addHandler(logging.NullHandler());logger.propagate=False
    return ServerProtocol,ClientProtocol,parse_uri,logger


class FrameGuard:
    """Consume frame headers before any declared payload is buffered by Sans-I/O."""
    def __init__(self,masked,now=time.monotonic):
        self.masked=masked;self.header=bytearray();self.remaining=0
        self.rate=Bucket(64,128,now());self.now=now
    def feed(self,data):
        pos=0
        while pos<len(data):
            if self.remaining:
                count=min(self.remaining,len(data)-pos);self.remaining-=count;pos+=count;continue
            self.header.append(data[pos]);pos+=1
            if len(self.header)<2:continue
            first,second=self.header[:2];length=second&127
            if first&0x70 or not first&0x80 or first&15 not in {1,2,8,9,10} or bool(second&128)!=self.masked:raise Rejected()
            extra=2 if length==126 else 8 if length==127 else 0
            if len(self.header)<2+extra:continue
            size=struct.unpack("!H" if extra==2 else "!Q",self.header[2:2+extra])[0] if extra else length
            if size>65536 or (first&15>=8 and size>125) or (extra==2 and size<126) or (extra==8 and size<65536):raise Rejected()
            if len(self.header)<2+extra+(4 if self.masked else 0):continue
            if not self.rate.take(1,self.now()):raise Rejected()
            self.header.clear();self.remaining=size


def read_request(sock,deadline):
    raw=bytearray()
    while b"\r\n\r\n" not in raw:
        sock.settimeout(max(.001,deadline-time.monotonic()))
        if time.monotonic()>=deadline:raise Rejected()
        chunk=sock.recv(min(1024,4097-len(raw)))
        if not chunk:raise Rejected()
        raw.extend(chunk)
        if len(raw)>4096:raise Rejected()
    head,body=bytes(raw).split(b"\r\n\r\n",1)
    lines=head.split(b"\r\n")
    if len(lines[0])>1024 or len(lines)-1>32:raise Rejected()
    try:
        method,target,version=lines[0].decode("ascii").split(" ")
        if any(ord(c)<33 or ord(c)>126 for c in target):raise Rejected()
        headers={}
        for line in lines[1:]:
            key,value=line.decode("ascii").split(":",1);key=key.lower()
            if not key or not all(c.isalnum() or c=="-" for c in key) or key in headers:raise Rejected()
            value=value.strip()
            if any(ord(c)<32 or ord(c)>126 for c in value):raise Rejected()
            headers[key]=value
        if version!="HTTP/1.1" or method not in {"GET","POST"} or "transfer-encoding" in headers:raise Rejected()
        length=headers.get("content-length","0")
        if not length.isdigit() or len(length)>3 or int(length)>256:raise Rejected()
        length=int(length)
        if method=="GET" and length:raise Rejected()
        if len(body)>length:raise Rejected()  # No pipelining or early WebSocket frame.
        while len(body)<length:
            sock.settimeout(max(.001,deadline-time.monotonic()))
            if time.monotonic()>=deadline:raise Rejected()
            chunk=sock.recv(length-len(body)+1)
            if not chunk:raise Rejected()
            body+=chunk
            if len(body)>length:raise Rejected()
        return method,target,headers,body,head+b"\r\n\r\n"
    except (UnicodeError,ValueError):raise Rejected() from None


class ParticipantServer:
    def __init__(self,config,control,*,clock=time.monotonic,wall=time.time):
        self.config,self.control=config,control;self.clock,self.wall=clock,wall
        self.context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);self.context.minimum_version=ssl.TLSVersion.TLSv1_2
        self.context.load_cert_chain(config["certificate"],config["private_key"])
        websocket_api()
        self.proof=config["enrollment_proof"];self.cookie_digest=None
        self.expiry=control["grant_expires_at"];self.enrollment_rate=Bucket(2,4,clock())
        self.lock=threading.RLock();self.slots=threading.BoundedSemaphore(4)
        self.stop=threading.Event();self.listener=None;self.acceptor=None;self.workers=set();self.sockets=set();self.media_active=False
        self.counters={"accepted":0,"rejected":0,"closed":0}
        self._media_outcomes=({'counters':dict.fromkeys(('route_seen','admitted','origin_rejected','auth_rejected',
            'query_rejected','active_rejected','dropped'),0),'attempts':[]} if config.get('development_enabled') is True else None)
    def _observe_media(self,action,attempt=None,**facts):
        try:return self._update_media_outcome(action,attempt,**facts)
        except Exception:return None  # Optional observations cannot change admission or cleanup.
    def _update_media_outcome(self,action,attempt,**facts):
        with self.lock:
            state=self._media_outcomes
            if state is None:return None
            if action=='counter':
                key=facts['key'];state['counters'][key]=min(2147483647,state['counters'][key]+1)
            elif action=='begin':
                if len(state['attempts'])==8:
                    state['counters']['dropped']=min(2147483647,state['counters']['dropped']+1);return None
                number=len(state['attempts'])+1
                state['attempts'].append(dict(attempt=number,phase='admission',result='pending',upstream_connected=False,
                    upstream_status=None,downstream_accepted=False));return number
            elif action=='update' and type(attempt) is int and 1<=attempt<=len(state['attempts']):
                record=state['attempts'][attempt-1]
                if record['result']=='pending':record.update(facts)
    def get_media_outcomes(self):
        """Strict-development local scalar snapshot; not a network endpoint or media proof."""
        try:
            with self.lock:
                if self._media_outcomes is None:return None
                snapshot={'counters':dict(self._media_outcomes['counters']),
                          'attempts':[dict(record) for record in self._media_outcomes['attempts']]}
            counters=('route_seen','admitted','origin_rejected','auth_rejected','query_rejected','active_rejected','dropped')
            if set(snapshot['counters'])!=set(counters) or any(type(v) is not int or not 0<=v<=2147483647 for v in snapshot['counters'].values()):return None
            if len(snapshot['attempts'])>8:return None
            for number,record in enumerate(snapshot['attempts'],1):
                if set(record)!=set(('attempt','phase','result','upstream_connected','upstream_status','downstream_accepted')):return None
                if type(record['attempt']) is not int or record['attempt']!=number:return None
                if record['phase'] not in ('admission','upstream_connect','upstream_upgrade','downstream_upgrade','relay','closed'):return None
                if record['result'] not in ('pending','ok','rejected','connection_refused','timeout','eof','os_error','protocol_error','limit','expired','stopped','other'):return None
                if any(type(record[k]) is not bool for k in ('upstream_connected','downstream_accepted')):return None
                status=record['upstream_status']
                if status is not None and (type(status) is not int or not 100<=status<=599):return None
            if len(json.dumps(snapshot,separators=(',',':')).encode('utf-8'))>4096:return None
            return snapshot
        except Exception:return None
    def _count(self,key):
        with self.lock:self.counters[key]=min(2**53-1,self.counters[key]+1)
    def start(self):
        if self.listener is not None or self.stop.is_set():raise Rejected()
        sock=socket.socket(socket.AF_INET6 if ":" in self.config["address"] else socket.AF_INET,socket.SOCK_STREAM)
        try:sock.bind((self.config["address"],self.config["port"]));sock.listen(4);sock.settimeout(.1)
        except Exception:sock.close();raise
        self.listener=sock;self.port=sock.getsockname()[1]
        self.acceptor=threading.Thread(target=self._accept,name="xr-participant-accept",daemon=True);self.acceptor.start()
    def _accept(self):
        while not self.stop.is_set():
            try:raw,_=self.listener.accept()
            except socket.timeout:continue
            except OSError:break
            if not self.slots.acquire(False):raw.close();self._count("rejected");continue
            deadline=time.monotonic()+5
            worker=threading.Thread(target=self._serve,args=(raw,deadline),name="xr-participant-peer",daemon=True)
            with self.lock:
                if self.stop.is_set():raw.close();self.slots.release();continue
                self.sockets.add(raw);self.workers.add(worker)
                try:worker.start()
                except Exception:
                    self.sockets.discard(raw);self.workers.discard(worker);raw.close();self.slots.release();continue
            self._count("accepted")
    def _headers(self):
        endpoint="wss://"+self.control["authority"]
        return {"Content-Security-Policy":f"default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self' {endpoint} data:; media-src 'self' blob:; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
                "Permissions-Policy":'xr-spatial-tracking=(self)',"X-Content-Type-Options":"nosniff",
                "Cache-Control":"no-store","Referrer-Policy":"no-referrer"}
    def respond(self,sock,status,body=b"",mime="text/plain",extra=None):
        names={200:"OK",303:"See Other",400:"Bad Request",403:"Forbidden",404:"Not Found"}
        headers=self._headers();headers.update({"Content-Type":mime,"Content-Length":str(len(body)),"Connection":"close"})
        headers.update(extra or {})
        raw=(f"HTTP/1.1 {status} {names[status]}\r\n"+"".join(f"{k}: {v}\r\n" for k,v in headers.items())+"\r\n").encode("ascii")
        sock.settimeout(5);sock.sendall(raw+body)
    def authenticated(self,headers):
        if self.wall()>=self.expiry or headers.get("host")!=self.config["authority"]:return False
        value=headers.get("cookie","")
        parts=[x.strip().split("=",1) for x in value.split(";")]
        tokens=[pair[1] for pair in parts if len(pair)==2 and pair[0]==COOKIE]
        return len(tokens)==1 and matches(GRANT,tokens[0]) and self.cookie_digest is not None and hmac.compare_digest(hashlib.sha256(tokens[0].encode()).digest(),self.cookie_digest)
    def _route(self,sock,request):
        method,target,headers,body,raw=request
        if headers.get("host")!=self.config["authority"]:raise Rejected()
        if method=="POST":
            if headers.get("origin")!=self.config["origin"] or headers.get("content-type")!="application/json":raise Rejected()
            if target=="/participant/enroll":
                with self.lock:
                    if not self.enrollment_rate.take(1,self.clock()) or self.wall()>=self.expiry:raise Rejected()
                    value=json.loads(body,object_pairs_hook=strict_object)
                    if type(value) is not dict or set(value)!={"proof"} or not matches(GRANT,value["proof"]):raise Rejected()
                    if not self.proof or not hmac.compare_digest(value["proof"],self.proof):raise Rejected()
                    cookie=secrets.token_urlsafe(32);self.cookie_digest=hashlib.sha256(cookie.encode()).digest();self.proof=""
                self.respond(sock,303,extra={"Location":"/participant/","Set-Cookie":f"{COOKIE}={cookie}; Secure; HttpOnly; SameSite=Strict; Path=/participant/; Max-Age={max(0,int(self.expiry-self.wall()))}"});return
            if target=="/participant/bootstrap" and self.authenticated(headers) and body==b"{}":
                value=dict(endpoint="wss://"+self.control["authority"]+"/xr-control",clientId=self.control["client_id"],grant=self.control["grant"],
                           media=self.config["media"],development_enabled=self.config["development_enabled"])
                encoded=json.dumps(value,separators=(",",":")).encode()
                if len(encoded)>4096:raise Rejected()
                self.respond(sock,200,encoded,"application/json");return
            raise Rejected()
        path=urlsplit(target)
        if path.scheme or path.netloc or path.fragment:raise Rejected()
        if path.path==MEDIA_PATH:
            self._observe_media('counter',key='route_seen')
            if headers.get("origin")!=self.config["origin"]:
                self._observe_media('counter',key='origin_rejected');raise Rejected()
            if not self.authenticated(headers):
                self._observe_media('counter',key='auth_rejected');raise Rejected()
            outcome=self._observe_media('begin')
            if len(path.query.encode("ascii"))>768 or any(ord(c)<33 or ord(c)>126 for c in path.query) or "@" in path.query:
                self._observe_media('counter',key='query_rejected');self._observe_media('update',outcome,result='rejected');raise Rejected()
            with self.lock:
                if self.media_active:
                    self._observe_media('counter',key='active_rejected');self._observe_media('update',outcome,result='rejected');raise Rejected()
                self.media_active=True
            self._observe_media('counter',key='admitted')
            try:self._proxy(sock,raw,path.query,outcome=outcome)
            except Exception:self._count('rejected')  # A WebSocket must never receive a subsequent HTTP response.
            finally:
                with self.lock:self.media_active=False
            return
        if path.query and not (target=="/participant/?dev=iwer" and self.config["development_enabled"] and self.authenticated(headers)):raise Rejected()
        asset=STATIC.get(path.path)
        if asset is None:raise Rejected()
        if path.path.endswith("iwer.min.js") and not (self.config["development_enabled"] and self.authenticated(headers)):raise Rejected()
        location=ROOT/asset[0]
        if location.stat().st_size>MAX_ASSET:raise Rejected()
        self.respond(sock,200,location.read_bytes(),asset[1])
    def _serve(self,raw,deadline):
        sock=None
        try:
            raw.settimeout(max(.001,deadline-time.monotonic()))
            sock=self.context.wrap_socket(raw,server_side=True,do_handshake_on_connect=False)
            with self.lock:self.sockets.discard(raw);self.sockets.add(sock)
            sock.do_handshake();self._route(sock,read_request(sock,deadline))
        except Exception:
            self._count("rejected")
            if sock is not None:
                try:self.respond(sock,403)
                except Exception:pass
        finally:
            if sock is not None:sock.close()
            raw.close()
            with self.lock:self.sockets.discard(raw);self.sockets.discard(sock);self.workers.discard(threading.current_thread())
            self.slots.release();self._count("closed")
    def _proxy(self,downstream,raw,query,*,outcome=None):
        try:self._proxy_owned(downstream,raw,query,outcome)
        except Exception as error:
            # Terminal branch records already retain their originating phase.
            result=('stopped' if self.stop.is_set() else 'connection_refused' if isinstance(error,ConnectionRefusedError)
                else 'timeout' if isinstance(error,TimeoutError) else 'os_error' if isinstance(error,OSError)
                else 'protocol_error' if isinstance(error,Rejected) else 'other')
            self._observe_media('update',outcome,result=result)
            raise
    def _proxy_owned(self,downstream,raw,query,outcome):
        ServerProtocol,ClientProtocol,parse_uri,logger=websocket_api()
        server=ServerProtocol(origins=[self.config["origin"]],extensions=[],max_size=65536,logger=logger)
        server.receive_data(raw);events=server.events_received()
        if len(events)!=1:raise Rejected()
        request=events[0];offers=request.headers.get_all("Sec-WebSocket-Extensions")
        if offers and offers!=["permessage-deflate; client_max_window_bits"]:raise Rejected()
        if request.headers.get_all("Sec-WebSocket-Protocol"):raise Rejected()
        self._observe_media('update',outcome,phase='upstream_connect')
        upstream=socket.create_connection(UPSTREAM,timeout=5)
        with self.lock:self.sockets.add(upstream)
        self._observe_media('update',outcome,upstream_connected=True,phase='upstream_upgrade')
        try:
            uri="ws://127.0.0.1:49100/sign_in"+("?"+query if query else "")
            client=ClientProtocol(parse_uri(uri),extensions=[],max_size=65536,logger=logger)
            client.send_request(client.connect());upstream.sendall(b"".join(client.data_to_send()))
            deadline=time.monotonic()+5;header=bytearray()
            while b'\r\n\r\n' not in header:
                upstream.settimeout(max(.001,deadline-time.monotonic()))
                if time.monotonic()>=deadline:
                    self._observe_media('update',outcome,result='timeout');raise Rejected()
                chunk=upstream.recv(4096)
                if not chunk:self._observe_media('update',outcome,result='eof');raise Rejected()
                header.extend(chunk)
                if b'\r\n\r\n' not in header and len(header)>4096:
                    self._observe_media('update',outcome,result='limit');raise Rejected()
            head,initial=bytes(header).split(b'\r\n\r\n',1)
            if len(head)+4>4096:self._observe_media('update',outcome,result='limit');raise Rejected()
            client.receive_data(head+b'\r\n\r\n');events=client.events_received()
            status=getattr(events[0],'status_code',None) if len(events)==1 else None
            if type(status) is int and 100<=status<=599:self._observe_media('update',outcome,upstream_status=status)
            if len(events)!=1 or status!=101:
                self._observe_media('update',outcome,result='rejected' if type(status) is int else 'protocol_error');raise Rejected()
            self._observe_media('update',outcome,phase='downstream_upgrade')
            response=server.accept(request);server.send_response(response);downstream.sendall(b"".join(server.data_to_send()))
            if response.status_code==101:self._observe_media('update',outcome,downstream_accepted=True,phase='relay')
            else:self._observe_media('update',outcome,result='rejected')
            self._relay(downstream,upstream,server,client,initial_upstream=initial,outcome=outcome)
        finally:
            upstream.close()
            with self.lock:self.sockets.discard(upstream)
    def _relay(self,downstream,upstream,server,client,initial_upstream=b'',*,outcome=None):
        from websockets.frames import Frame,OP_TEXT,OP_BINARY,OP_CLOSE
        sockets=[downstream,upstream];protocols=[server,client];guards=[FrameGuard(True),FrameGuard(False)]
        queues=[deque(),deque()];queued=[0,0];started=[None,None];idle=time.monotonic();born=idle
        def receive(index,chunk,now):
            guards[index].feed(chunk);protocols[index].receive_data(chunk)
            for event in protocols[index].events_received():
                if not isinstance(event,Frame):raise Rejected()
                if event.opcode==OP_CLOSE:
                    self._observe_media('update',outcome,phase='closed',result='ok');return False
                if event.opcode==OP_TEXT:protocols[1-index].send_text(event.data)
                elif event.opcode==OP_BINARY:protocols[1-index].send_binary(event.data)
            for destination in (0,1):
                for output in protocols[destination].data_to_send():
                    if not output:self._observe_media('update',outcome,result='eof');return False
                    if len(queues[destination])>=4 or queued[destination]+len(output)>256*1024:
                        self._observe_media('update',outcome,result='limit');raise Rejected()
                    queues[destination].append(memoryview(output));queued[destination]+=len(output)
                    if started[destination] is None:started[destination]=now
            return True
        if initial_upstream and not receive(1,initial_upstream,idle):return
        for sock in sockets:sock.setblocking(False)
        with selectors.DefaultSelector() as selector:
            for index,sock in enumerate(sockets):selector.register(sock,selectors.EVENT_READ,index)
            while not self.stop.is_set():
                now=time.monotonic()
                if now-idle>=30 or now-born>=900 or self.wall()>=self.expiry:
                    self._observe_media('update',outcome,result='expired' if now-born>=900 or self.wall()>=self.expiry else 'timeout');raise Rejected()
                for index in (0,1):
                    if started[index] is not None and now-started[index]>=5:
                        self._observe_media('update',outcome,result='timeout');raise Rejected()
                    selector.modify(sockets[index],selectors.EVENT_READ|(selectors.EVENT_WRITE if queues[index] else 0),index)
                selected=selector.select(.1)
                if isinstance(downstream,ssl.SSLSocket) and downstream.pending() and not any(key.data==0 for key,_ in selected):
                    selected.append((selector.get_key(downstream),selectors.EVENT_READ))
                for key,mask in selected:
                    index=key.data;sock=sockets[index]
                    if mask&selectors.EVENT_READ:
                        try:chunk=sock.recv(16384)
                        except (BlockingIOError,ssl.SSLWantReadError,ssl.SSLWantWriteError):chunk=None
                        if chunk==b"":self._observe_media('update',outcome,result='stopped' if self.stop.is_set() else 'eof');return
                        if chunk:
                            idle=now
                            if not receive(index,chunk,now):return
                    if mask&selectors.EVENT_WRITE and queues[index]:
                        try:count=sock.send(queues[index][0])
                        except (BlockingIOError,ssl.SSLWantWriteError,ssl.SSLWantReadError):continue
                        if count<=0:raise Rejected()
                        queued[index]-=count;queues[index][0]=queues[index][0][count:]
                        if not queues[index][0]:queues[index].popleft()
                        if not queues[index]:started[index]=None
            self._observe_media('update',outcome,result='stopped')
    def shutdown(self):
        self.stop.set();deadline=time.monotonic()+10
        if self.listener is not None:self.listener.close()
        with self.lock:sockets=tuple(self.sockets);workers=tuple(self.workers)
        for sock in sockets:
            try:sock.shutdown(socket.SHUT_RDWR)
            except OSError:pass
            sock.close()
        for thread in ((self.acceptor,) if self.acceptor else ())+workers:
            thread.join(max(0,deadline-time.monotonic()))
        self.proof="";self.control=dict(self.control,grant="");self.cookie_digest=None
        if any(t.is_alive() for t in workers) or (self.acceptor and self.acceptor.is_alive()):raise Rejected()
        self.listener=self.acceptor=None


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--private-config",required=True,type=Path)
    args=parser.parse_args(argv);server=None
    try:
        config,control=load_config(args.private_config);server=ParticipantServer(config,control);server.start()
        while not server.stop.wait(.25):pass
        return 0
    except KeyboardInterrupt:return 0
    except Exception:
        print("Participant host unavailable.",file=sys.stderr);return 2
    finally:
        if server is not None:server.shutdown()


if __name__=="__main__":raise SystemExit(main())
