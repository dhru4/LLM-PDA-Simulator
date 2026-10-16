"""Offline real TLS loopback tests using the pinned public Sans-I/O dependency."""
import json
import os
from pathlib import Path
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from test_xr_gateway_protocol import ROOT, GRANT, hello, wire, p
from test_xr_gateway_host import fixture
from llmpda_xr_gateway.dispatcher import Dispatcher
from llmpda_xr_gateway.session import Sessions
from llmpda_xr_gateway.wss import WssServer, HeaderGuard, server_protocol, validate_upgrade, SUBPROTOCOL, quiet_logger

PINNED = Path(os.environ.get("XR_GATEWAY_WEBSOCKETS_PATH", str(Path.home() / "AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle")))
if PINNED.is_dir(): sys.path.insert(0,str(PINNED))
from websockets.client import ClientProtocol
from websockets.frames import Frame, OP_TEXT, OP_BINARY, OP_PING
from websockets.protocol import OPEN
from websockets.uri import parse_uri


def request(authority="localhost:9443"):
    client=ClientProtocol(parse_uri("wss://"+authority+"/xr-control"),origin="https://localhost",subprotocols=[SUBPROTOCOL],logger=quiet_logger())
    return client,client.connect()


def opened():
    server=server_protocol(["https://localhost"])
    _,req=request(); server.receive_data(req.serialize())
    event=server.events_received()[0]; validate_upgrade(event,"localhost:9443",["https://localhost"])
    server.send_response(server.accept(event)); server.data_to_send()
    return server


class WssTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=Path(tempfile.mkdtemp(prefix="llmpda-wss-test-"))
        cls.private=cls.temp/"private"
        result=subprocess.run([shutil.which("pwsh") or "pwsh", "-NoProfile","-File",str(ROOT/"tools/create_xr_gateway_credentials.ps1"),"-PrivateDirectory",str(cls.private)],capture_output=True,text=True)
        if result.returncode:
            shutil.rmtree(cls.temp)
            raise AssertionError("Ephemeral credential setup failed: " + result.stderr)

    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.temp)

    def setUp(self):
        host,self.service,*_=fixture()
        self.dispatch=Dispatcher(host,Sessions(GRANT,"xr-client",p.COMMANDS))
        self.server=WssServer(self.dispatch,port=0,authority="localhost:9443",origins=["https://localhost"],
                              certificate=str(self.private/"server.pem"),private_key=str(self.private/"server-key.pem"))
        self.server.start()
        self.addCleanup(self.server.shutdown)

    def tls(self):
        context=ssl.create_default_context(cafile=str(self.private/"ca.pem"))
        return context.wrap_socket(socket.create_connection(("127.0.0.1",self.server.port),timeout=2),server_hostname="localhost")

    def connect(self):
        sock=self.tls(); self.addCleanup(sock.close)
        client,req=request(); client.send_request(req)
        sock.sendall(b"".join(client.data_to_send()))
        client.receive_data(sock.recv(2048)); events=client.events_received()
        self.assertEqual(events[0].status_code,101)
        self.assertEqual(client.state,OPEN)
        return sock,client

    def receive(self,sock,client):
        deadline=time.monotonic()+2
        sock.settimeout(.1)
        while time.monotonic()<deadline:
            self.dispatch.update()
            try: data=sock.recv(2048)
            except socket.timeout: continue
            self.assertTrue(data)
            client.receive_data(data)
            for event in client.events_received():
                if isinstance(event,Frame) and event.opcode==OP_TEXT: return p.decode(bytes(event.data),server=True)
        self.fail("No correlated result before deadline")

    def test_pre_tls_slots_bound_pending_handshakes(self):
        first=socket.create_connection(("127.0.0.1",self.server.port)); self.addCleanup(first.close)
        second=socket.create_connection(("127.0.0.1",self.server.port)); self.addCleanup(second.close)
        deadline=time.monotonic()+1
        while len(self.server.workers)<2 and time.monotonic()<deadline: time.sleep(.01)
        third=socket.create_connection(("127.0.0.1",self.server.port)); self.addCleanup(third.close)
        third.settimeout(1)
        self.assertEqual(third.recv(1),b"")
        self.assertLessEqual(len(self.server.workers),2)
        self.assertEqual(self.service.mutations,[])
        self.assertGreaterEqual(self.server.counts["rejected"],1)

    def test_tls_required_origin_path_headers_and_subprotocol(self):
        with self.assertRaises(ssl.SSLCertVerificationError):
            context=ssl.create_default_context()
            raw=socket.create_connection(("127.0.0.1",self.server.port),timeout=2)
            try: context.wrap_socket(raw,server_hostname="localhost")
            finally: raw.close()
        for change in ("origin","duplicate","host","path","protocol","compression"):
            _,req=request()
            if change=="origin": del req.headers["Origin"]
            if change=="duplicate": req.headers["Origin"]="https://localhost"
            if change=="host": req.headers["Host"]="evil"
            if change=="path": req.path="/xr-control?grant=bad"
            if change=="protocol": del req.headers["Sec-WebSocket-Protocol"]
            if change=="compression": req.headers["Sec-WebSocket-Extensions"]="permessage-deflate"
            with self.subTest(change=change),self.assertRaises(p.ProtocolError): validate_upgrade(req,"localhost:9443",["https://localhost"])
        for data in (b"X"*4097,b"GET / HTTP/1.1\r\n"+b"X: a\r\n"*33+b"\r\n"):
            with self.assertRaises(p.ProtocolError): HeaderGuard().feed(data)
        self.assertEqual(self.service.mutations,[])

    def test_huge_frame_header_rejected_before_payload_allocation(self):
        server=opened()
        server.receive_data(b"\x81\xff"+struct.pack("!Q",2**63-1))
        self.assertNotEqual(server.state,OPEN)
        self.assertEqual(server.events_received(),[])
        output=b"".join(server.data_to_send())
        self.assertLess(len(output),2048)
        self.assertIn(struct.pack("!H",1009),output)
        self.assertEqual(self.service.mutations,[])

    def test_fragments_binary_compression_slowloris_and_flood_rejected(self):
        # Native worker path, not only standalone protocol checks.
        for frame in (Frame(OP_TEXT,b"{}",fin=False), Frame(OP_BINARY,b"{}")):
            sock,client=self.connect(); sock.sendall(frame.serialize(mask=True)); sock.settimeout(1)
            self.assertEqual(sock.recv(2048),b""); sock.close()
            time.sleep(.08)
        sock,client=self.connect()
        sock.sendall(Frame(OP_PING,b"").serialize(mask=True)*9)
        sock.settimeout(1); self.assertEqual(sock.recv(2048),b""); sock.close()
        time.sleep(.08)
        # Complete ping followed by a partial text frame must still hit the 2s deadline.
        sock,client=self.connect()
        start=time.monotonic()
        sock.sendall(Frame(OP_PING,b"").serialize(mask=True)+b"\x81")
        sock.settimeout(3)
        data=sock.recv(2048)
        if data: data=sock.recv(2048)
        self.assertEqual(data,b""); self.assertLess(time.monotonic()-start,2.8)
        self.assertEqual(self.service.mutations,[])

    def test_verified_tls_roundtrip_and_no_secret_logging(self):
        sock,client=self.connect()
        self.assertIn(sock.version(),{"TLSv1.2","TLSv1.3"})
        client.send_text(hello().encode()); sock.sendall(b"".join(client.data_to_send()))
        enrollment=self.receive(sock,client)
        self.assertEqual(enrollment.sequence,1)
        client.send_text(wire(session=enrollment.session_id).encode()); sock.sendall(b"".join(client.data_to_send()))
        result=self.receive(sock,client)
        self.assertEqual(result.request_id,format(2,"032x")); self.assertEqual(result.payload["state"],"EMPTY")
        self.assertNotIn(GRANT,p.compact(dict(result.payload)))
        self.assertFalse(quiet_logger().isEnabledFor(50))
        self.assertEqual(self.service.mutations,[])
        self.assertIsNotNone(self.server.socket_buffers)
