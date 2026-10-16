"""Verified loopback TLS and public Sans-I/O tests; no native/media claim."""
import base64
import contextlib
import hashlib
import http.client
import json
from pathlib import Path
import re
import socket
import ssl
import struct
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit
import test_xr_gateway_wss as legacy
from tools import serve_xr_participant as web


class WebHostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):legacy.WssTests.setUpClass.__func__(cls)
    @classmethod
    def tearDownClass(cls):legacy.WssTests.tearDownClass.__func__(cls)
    def setUp(self):
        self.config=dict(address='127.0.0.1',port=0,authority='localhost:8443',origin='https://localhost:8443',
            certificate=str(self.private/'server.pem'),private_key=str(self.private/'server-key.pem'),enrollment_proof='P'*43,
            development_enabled=True,media=dict(perEyeWidth=1024,perEyeHeight=1024,deviceFrameRate=60,maxStreamingBitrateKbps=50000))
        self.control=dict(authority='localhost:9443',client_id='xr-client',grant='G'*43,grant_expires_at=time.time()+899)
        self.server=web.ParticipantServer(self.config,self.control);self.server.start();self.addCleanup(self.server.shutdown)
        self.tls=ssl.create_default_context(cafile=str(self.private/'ca.pem'))
    def request(self,path,method='GET',body=None,headers=None):
        conn=http.client.HTTPSConnection('localhost',self.server.port,context=self.tls,timeout=2)
        values={'Host':self.config['authority'],'Origin':self.config['origin']};values.update(headers or {})
        if body is not None:values['Content-Type']='application/json'
        try:
            # Bind the fixture's TCP destination explicitly: localhost may try ::1
            # first on an IPv4-only listener. Keep the actual TLS name/verification.
            raw=socket.create_connection(('127.0.0.1',self.server.port),timeout=2)
            try:conn.sock=self.tls.wrap_socket(raw,server_hostname=conn.host)
            except BaseException:raw.close();raise
            conn.request(method,path,body=body,headers=values);reply=conn.getresponse();return reply.status,dict(reply.getheaders()),reply.read()
        finally:conn.close()
    def enroll(self):
        status,headers,_=self.request('/participant/enroll','POST',json.dumps({'proof':'P'*43}))
        self.assertEqual(status,303);return headers['Set-Cookie'].split(';',1)[0]
    def use_profile(self,development_enabled):
        self.server.shutdown()
        self.config=dict(self.config,development_enabled=development_enabled)
        self.server=web.ParticipantServer(self.config,self.control)
        self.server.start();self.addCleanup(self.server.shutdown)
    def assert_security_headers(self,headers):
        directives={}
        for directive in headers['Content-Security-Policy'].split(';'):
            name,*tokens=directive.split()
            self.assertNotIn(name,directives,'Duplicate CSP directive')
            directives[name]=tokens
        expected={
            'default-src':["'none'"], 'script-src':["'self'"], 'style-src':["'self'"],
            'img-src':["'self'",'blob:'],
            'connect-src':["'self'",'wss://'+self.control['authority'],'data:'],
            'media-src':["'self'",'blob:'], 'worker-src':["'self'",'blob:'],
            'frame-ancestors':["'none'"], 'base-uri':["'none'"], 'form-action':["'self'"]}
        self.assertEqual(directives,expected)
        for name,tokens in directives.items():
            if name!='connect-src':self.assertNotIn('data:',tokens)
            for forbidden in ('*',"'unsafe-inline'","'unsafe-eval'",'https:','wss:'):
                self.assertNotIn(forbidden,tokens)
        for name,value in {'Permissions-Policy':'xr-spatial-tracking=(self)',
                           'X-Content-Type-Options':'nosniff','Cache-Control':'no-store',
                           'Referrer-Policy':'no-referrer'}.items():
            self.assertEqual(headers[name],value)
        for secret in ('P'*43,'G'*43):self.assertNotIn(secret,repr(headers))
        return directives
    def media(self,cookie):
        sock=self.tls.wrap_socket(socket.create_connection(('127.0.0.1',self.server.port),timeout=2),server_hostname='localhost');self.addCleanup(sock.close)
        client=legacy.ClientProtocol(legacy.parse_uri('wss://localhost:8443/participant/media/sign_in'),origin=self.config['origin'],logger=legacy.quiet_logger())
        request=client.connect();request.headers['Cookie']=cookie;request.headers['Sec-WebSocket-Extensions']='permessage-deflate; client_max_window_bits'
        client.send_request(request);sock.sendall(b''.join(client.data_to_send()));return sock,client
    def upstream(self,initial=b'hello'):
        listener=socket.socket();listener.bind(web.UPSTREAM);listener.listen(1);listener.settimeout(3)
        stop=threading.Event();seen=[];errors=[]
        def run():
            peer=None
            try:
                peer,_=listener.accept();peer.settimeout(.1)
                Server,*_=web.websocket_api();protocol=Server(extensions=[],max_size=65536,logger=legacy.quiet_logger())
                deadline=time.monotonic()+3
                while time.monotonic()<deadline and not stop.is_set():
                    try:chunk=peer.recv(4096)
                    except socket.timeout:continue
                    if not chunk:break
                    protocol.receive_data(chunk)
                    for event in protocol.events_received():
                        if hasattr(event,'headers'):
                            seen.append(event);protocol.send_response(protocol.accept(event));protocol.send_text(initial)
                        elif isinstance(event,legacy.Frame) and event.opcode==legacy.OP_TEXT:protocol.send_text(event.data)
                    output=b''.join(protocol.data_to_send())
                    if output:peer.sendall(output)
            except (OSError,ValueError) as exc:
                if not stop.is_set():errors.append(type(exc).__name__)
            finally:
                if peer:peer.close()
                listener.close()
        thread=threading.Thread(target=run);thread.start()
        def cleanup():stop.set();listener.close();thread.join(4);self.assertFalse(thread.is_alive())
        self.addCleanup(cleanup);return seen,errors
    @contextlib.contextmanager
    def raw_upstream(self,response):
        """Real loopback peer for HTTP/malformed/EOF/timeout boundary receipts."""
        listener=socket.socket();listener.bind(web.UPSTREAM);listener.listen(1);listener.settimeout(7)
        stop=threading.Event();errors=[]
        def run():
            peer=None
            try:
                peer,_=listener.accept();peer.settimeout(7);request=b''
                while b'\r\n\r\n' not in request:
                    chunk=peer.recv(4096)
                    if not chunk:return
                    request+=chunk
                if response is None:stop.wait(7)
                elif response:peer.sendall(response)
            except OSError as error:
                if not stop.is_set():errors.append(type(error).__name__)
            finally:
                if peer:peer.close()
                listener.close()
        thread=threading.Thread(target=run);thread.start()
        try:yield
        finally:
            stop.set();listener.close();thread.join(8);self.assertFalse(thread.is_alive());self.assertEqual(errors,[])
    def wait_media_record(self,number,*,terminal=True):
        deadline=time.monotonic()+7
        while time.monotonic()<deadline:
            snapshot=self.server.get_media_outcomes()
            if snapshot and len(snapshot['attempts'])>=number:
                record=snapshot['attempts'][number-1]
                if (not terminal and record['downstream_accepted']) or (terminal and record['result']!='pending'):return record
            time.sleep(.01)
        self.fail('No bounded media outcome')
    def test_enrollment_cookie_bootstrap_is_exact_origin_one_use_and_secret_safe(self):
        for development_enabled in (False,True):
            with self.subTest(development_enabled=development_enabled):
                self.use_profile(development_enabled)
                status,page_headers,_=self.request('/participant/');self.assertEqual(status,200)
                self.assert_security_headers(page_headers)
                self.assertEqual(self.request('/participant/enroll','POST','{"proof":"'+('P'*43)+'"}',{'Origin':'https://wrong'})[0],403)
                status,enrollment_headers,_=self.request('/participant/enroll','POST',json.dumps({'proof':'P'*43}))
                self.assertEqual(status,303);self.assert_security_headers(enrollment_headers)
                cookie=enrollment_headers['Set-Cookie'].split(';',1)[0]
                for attribute in ('Secure','HttpOnly','SameSite=Strict','Path=/participant'):
                    self.assertIn(attribute,enrollment_headers['Set-Cookie'])
                self.assertEqual(self.request('/participant/enroll','POST',json.dumps({'proof':'P'*43}))[0],403)
                status,headers,body=self.request('/participant/bootstrap','POST','{}',{'Cookie':cookie});self.assertEqual(status,200)
                self.assertEqual(json.loads(body)['grant'],'G'*43);self.assertLessEqual(len(body),4096)
                self.assertEqual(json.loads(body)['development_enabled'],development_enabled)
                self.assertEqual(headers['Cache-Control'],'no-store');self.assertNotIn('unsafe-inline',headers['Content-Security-Policy'])
                self.assert_security_headers(headers)
                self.assertEqual(headers['Content-Security-Policy'],page_headers['Content-Security-Policy'])
                self.assertEqual(headers['Content-Security-Policy'],enrollment_headers['Content-Security-Policy'])
                self.assertNotIn('G'*43,repr(headers));self.assertEqual(self.server.proof,'');self.assertNotIn(cookie.split('=')[1],repr(self.server.cookie_digest))
                self.assertEqual(self.request('/participant/bootstrap','POST','{}',{'Cookie':cookie,'Origin':'null'})[0],403)
    def test_csp_pinned_sdk_data_probe_is_local_and_other_directives_stay_closed(self):
        # Verified TLS policy and immutable SDK bytes, not a browser fetch/decode substitute.
        for development_enabled in (False,True):
            with self.subTest(development_enabled=development_enabled):
                self.use_profile(development_enabled)
                cookie=self.enroll()
                status,headers,sdk=self.request('/participant/xr_participant/vendor/cloudxr.js',headers={'Cookie':cookie})
                self.assertEqual(status,200);self.assert_security_headers(headers)
                self.assertEqual(hashlib.sha256(sdk).hexdigest(),'c8849de91ffa06abddc282f64d2b406f6e27b135ac567d473b6397d3634b1a7a')
                probes=re.findall(rb'data:image/avif;base64,[A-Za-z0-9+/=]+',sdk)
                self.assertEqual(len(probes),1)
                probe=probes[0];self.assertEqual(len(probe),1343)
                self.assertEqual(hashlib.sha256(probe).hexdigest(),'138c89cb6435e50728ccbd677bdb726557ec883c69060120239fe7de5c0ceef1')
                parsed=urlsplit(probe.decode('ascii'))
                self.assertEqual((parsed.scheme,parsed.netloc,parsed.query,parsed.fragment),('data','','',''))
                mime,payload=parsed.path.split(',',1)
                self.assertEqual(mime,'image/avif;base64');self.assertTrue(base64.b64decode(payload,validate=True))
    def test_unauthenticated_bootstrap_media_and_duplicate_connection_reject(self):
        self.assertEqual(self.request('/participant/bootstrap','POST','{}')[0],403)
        self.assertEqual(self.request(web.MEDIA_PATH)[0],403)
        cookie=self.enroll();self.upstream();sock,client=self.media(cookie);client.receive_data(sock.recv(4096));self.assertEqual(client.events_received()[0].status_code,101)
        self.assertEqual(self.request(web.MEDIA_PATH,headers={'Cookie':cookie})[0],403)
        self.assertTrue(self.server.media_active);sock.close()
    def test_pre_tls_slots_deadlines_headers_and_body_are_bounded(self):
        sockets=[socket.create_connection(('127.0.0.1',self.server.port)) for _ in range(4)]
        for sock in sockets:self.addCleanup(sock.close)
        deadline=time.monotonic()+2
        while len(self.server.workers)<4 and time.monotonic()<deadline:time.sleep(.01)
        extra=socket.create_connection(('127.0.0.1',self.server.port));extra.settimeout(2)
        try:self.assertEqual(extra.recv(1),b'')
        finally:extra.close()
        self.assertLessEqual(len(self.server.workers),4)
        for sock in sockets:sock.close()
        deadline=time.monotonic()+2
        while self.server.workers and time.monotonic()<deadline:time.sleep(.01)
        for raw in (b'GET / HTTP/1.1\r\n'+b'X: a\r\n'*33+b'\r\n',b'GET / HTTP/1.1\r\nX: '+b'a'*4096+b'\r\n\r\n',b'POST / HTTP/1.1\r\nContent-Length: 257\r\n\r\n',b'POST / HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n'):
            a,b=socket.socketpair()
            try:a.sendall(raw);self.assertRaises(web.Rejected,web.read_request,b,time.monotonic()+.1)
            finally:a.close();b.close()
        a,b=socket.socketpair()
        try:self.assertRaises(web.Rejected,web.read_request,b,time.monotonic()-1)
        finally:a.close();b.close()
    def test_static_map_traversal_and_proxy_upstream_are_fixed(self):
        for path in ('/../../AGENTS.md','/participant/%2e%2e/AGENTS.md','/participant/?host=evil','http://evil/participant/','/participant/media/elsewhere'):
            self.assertEqual(self.request(path)[0],403)
        status,_,body=self.request('/participant/');self.assertEqual(status,200);self.assertIn(b'participant',body)
        self.assertEqual(web.UPSTREAM,('127.0.0.1',49100));self.assertEqual(self.request('/participant/?dev=iwer')[0],403)
    def test_media_declared_oversize_fragment_compression_and_backlog_reject(self):
        for header in (b'\x82\x7f'+struct.pack('!Q',65537),b'\x02\x00',b'\xc2\x00',b'\x89\x7e\x00\x7e'):
            with self.subTest(header=header),self.assertRaises(web.Rejected):web.FrameGuard(False).feed(header)
        guard=web.FrameGuard(False,now=lambda:0)
        with self.assertRaises(web.Rejected):guard.feed(b'\x89\x00'*129)
        # Five coalesced messages exceed the fixed four-output queue before writes.
        Server,Client,uri,logger=web.websocket_api();server=Server(logger=logger);client=Client(uri('ws://localhost/sign_in'),logger=logger)
        req=client.connect();client.send_request(req);server.receive_data(b''.join(client.data_to_send()));request=server.events_received()[0];server.send_response(server.accept(request));client.receive_data(b''.join(server.data_to_send()));client.events_received()
        a,b=socket.socketpair();c,d=socket.socketpair()
        try:
            with self.assertRaises(web.Rejected):self.server._relay(a,c,server,client,initial_upstream=b'\x81\x01x'*5)
        finally:
            for sock in (a,b,c,d):sock.close()
    def test_proxy_close_and_shutdown_join_all_owned_workers(self):
        cookie=self.enroll();seen,errors=self.upstream();sock,client=self.media(cookie);frames=[];status=None;deadline=time.monotonic()+2
        while not frames and time.monotonic()<deadline:
            client.receive_data(sock.recv(4096))
            for event in client.events_received():
                if hasattr(event,'status_code'):status=event.status_code;self.assertFalse(event.headers.get_all('Sec-WebSocket-Extensions'))
                elif isinstance(event,legacy.Frame):frames.append(bytes(event.data))
        self.assertEqual(status,101);self.assertEqual(frames,[b'hello']);self.assertNotIn('Cookie',seen[0].headers);self.assertEqual(seen[0].path,'/sign_in')
        client.send_text(b'bounded');sock.sendall(b''.join(client.data_to_send()));client.receive_data(sock.recv(4096));self.assertEqual(bytes(client.events_received()[0].data),b'bounded')
        self.server.shutdown();self.assertFalse(self.server.workers);self.assertFalse(self.server.sockets);self.assertFalse(self.server.media_active)
        self.assertEqual(errors,[])

    def test_media_outcomes_disabled_by_default_and_snapshot_is_copied(self):
        for enabled in (False,None,1,'true'):
            with self.subTest(enabled=enabled):
                self.use_profile(enabled);self.assertIsNone(self.server.get_media_outcomes())
                self.assertEqual(self.request(web.MEDIA_PATH)[0],403)
                self.assertIsNone(self.server._media_outcomes);self.assertIsNone(self.server.get_media_outcomes())
        self.use_profile(True);cookie=self.enroll()
        self.assertEqual(self.request(web.MEDIA_PATH+'?bad=@SECRET',headers={'Cookie':cookie})[0],403)
        original=self.server.get_media_outcomes();copy=self.server.get_media_outcomes()
        copy['counters']['dropped']=123;copy['attempts'][0]['phase']='SECRET';copy['attempts'].append({})
        self.assertEqual(self.server.get_media_outcomes(),original)
        self.assertEqual(set(original),{'counters','attempts'})
        self.assertLessEqual(len(json.dumps(original).encode('utf-8')),4096);self.assertNotIn('SECRET',repr(original))
        with patch.object(self.server,'_media_outcomes',{'counters':{'secret':'SECRET'},'attempts':[]}):self.assertIsNone(self.server.get_media_outcomes())

    def test_media_outcomes_record_admission_connect_upgrade_and_rejection_without_secrets(self):
        self.assertEqual(self.request(web.MEDIA_PATH)[0],403)
        self.assertEqual(self.request(web.MEDIA_PATH,headers={'Origin':'https://SECRET'})[0],403)
        cookie=self.enroll()
        self.assertEqual(self.request(web.MEDIA_PATH+'?bad=@SECRET',headers={'Cookie':cookie})[0],403)
        record=self.wait_media_record(1);self.assertEqual((record['phase'],record['result']),('admission','rejected'))
        # A real closed loopback listener produces a typed connection-refused receipt.
        sock,client=self.media(cookie);sock.settimeout(7);self.assertEqual(sock.recv(4096),b'');sock.close()
        record=self.wait_media_record(2);self.assertEqual((record['phase'],record['result']),('upstream_connect','connection_refused'))
        self.assertFalse(record['upstream_connected']);self.assertIsNone(record['upstream_status'])
        cases=((b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n','rejected',403),
               (b'NOT HTTP\r\n\r\n','protocol_error',None),(b'','eof',None),(None,'timeout',None))
        for number,(response,result,status) in enumerate(cases,3):
            with self.subTest(result=result),self.raw_upstream(response):
                sock,client=self.media(cookie);sock.settimeout(7);self.assertEqual(sock.recv(4096),b'');sock.close()
                record=self.wait_media_record(number)
                self.assertEqual((record['phase'],record['result']),('upstream_upgrade',result));self.assertTrue(record['upstream_connected'])
                self.assertEqual(record['upstream_status'],status);self.assertFalse(record['downstream_accepted'])
        snapshot=self.server.get_media_outcomes()
        self.assertEqual(snapshot['counters']['auth_rejected'],1);self.assertEqual(snapshot['counters']['origin_rejected'],1)
        self.assertEqual(snapshot['counters']['query_rejected'],1);self.assertEqual(len(snapshot['attempts']),6)
        for secret in ('SECRET','P'*43,'G'*43,cookie):self.assertNotIn(secret,repr(snapshot))
        self.assertTrue(all(set(record)=={'attempt','phase','result','upstream_connected','upstream_status','downstream_accepted'} for record in snapshot['attempts']))

    def test_media_outcomes_cap_attempts_and_do_not_change_acceptance(self):
        cookie=self.enroll()
        for _ in range(3):self.assertEqual(self.request(web.MEDIA_PATH)[0],403)
        self.assertEqual(self.server.get_media_outcomes()['attempts'],[])
        for _ in range(10):self.assertEqual(self.request(web.MEDIA_PATH+'?bad=@',headers={'Cookie':cookie})[0],403)
        snapshot=self.server.get_media_outcomes();self.assertEqual(len(snapshot['attempts']),8);self.assertEqual(snapshot['counters']['dropped'],2)
        self.assertEqual([r['attempt'] for r in snapshot['attempts']],list(range(1,9)))
        self.upstream();sock,client=self.media(cookie);client.receive_data(sock.recv(4096));self.assertEqual(client.events_received()[0].status_code,101)
        self.assertEqual(self.server.get_media_outcomes()['counters']['dropped'],3)
        self.assertEqual(self.server.get_media_outcomes()['counters']['admitted'],1)
        self.assertEqual(self.request(web.MEDIA_PATH,headers={'Cookie':cookie})[0],403)
        self.assertEqual(self.server.get_media_outcomes()['counters']['active_rejected'],1)
        sock.close()
        with self.server.lock:self.server._media_outcomes['counters']['route_seen']=2147483647
        self.assertEqual(self.request(web.MEDIA_PATH)[0],403)
        self.assertEqual(self.server.get_media_outcomes()['counters']['route_seen'],2147483647)
        self.assertLessEqual(len(json.dumps(self.server.get_media_outcomes()).encode('utf-8')),4096)

    def test_media_outcome_shutdown_and_relay_completion_are_truthful(self):
        cookie=self.enroll();self.upstream();sock,client=self.media(cookie)
        client.receive_data(sock.recv(4096));self.assertEqual(client.events_received()[0].status_code,101)
        record=self.wait_media_record(1,terminal=False)
        self.assertEqual(record,dict(attempt=1,phase='relay',result='pending',upstream_connected=True,upstream_status=101,downstream_accepted=True))
        client.send_close(1000);sock.sendall(b''.join(client.data_to_send()))
        record=self.wait_media_record(1);self.assertEqual((record['phase'],record['result']),('closed','ok'));sock.close()
        self.server.shutdown();self.assertEqual(self.server.get_media_outcomes()['attempts'][0],record)
        # Instrumentation failures never change real TLS/upgrade/relay cleanup.
        self.use_profile(True);cookie=self.enroll();self.upstream()
        with patch.object(self.server,'_update_media_outcome',side_effect=RuntimeError('SECRET-diagnostic')):
            sock,client=self.media(cookie);client.receive_data(sock.recv(4096));self.assertEqual(client.events_received()[0].status_code,101)
            self.assertTrue(self.server.media_active);self.server.shutdown()
        self.assertEqual(self.server.workers,set());self.assertEqual(self.server.sockets,set());self.assertFalse(self.server.media_active)
        self.assertEqual(self.server.get_media_outcomes()['attempts'],[])
        self.use_profile(True);cookie=self.enroll();self.upstream();sock,client=self.media(cookie)
        client.receive_data(sock.recv(4096));self.assertEqual(client.events_received()[0].status_code,101)
        self.wait_media_record(1,terminal=False);self.server.shutdown();record=self.wait_media_record(1)
        self.assertEqual(record['result'],'stopped');self.assertEqual(record['phase'],'relay')
        self.assertTrue(record['upstream_connected']);self.assertEqual(record['upstream_status'],101);self.assertTrue(record['downstream_accepted'])
        self.assertEqual(self.server.workers,set());self.assertEqual(self.server.sockets,set())
