import copy
import json
import unittest
from test_xr_interface_preparation import p,wire,host_fixture,select,execute


class InterfaceProtocolTests(unittest.TestCase):
    def test_v4_prepare_exact_payload_and_subprotocol_pin(self):
        from llmpda_xr_gateway.wss import subprotocol
        raw=wire("PREPARE",{"host_revision":1})
        self.assertEqual(p.decode(raw,version=4).type,"PREPARE")
        self.assertEqual(subprotocol(4),"llmpda.xr.control.v4")
        for payload in ({},{"host_revision":True},{"host_revision":1,"context":{}},{"host_revision":1,"path":"private"}):
            with self.assertRaises(p.ProtocolError): p.decode(wire("PREPARE",payload),version=4)
        for version in (1,2,3):
            with self.assertRaises(p.ProtocolError): p.decode(raw,version=version)

        # Exercise the real TLS worker: direct Dispatcher.receive fixtures would
        # hide a missing receive clock at the transport/audit boundary.
        import socket
        import ssl
        import tempfile
        import time
        import test_xr_gateway_wss as transport
        from test_xr_command_audit import FsyncControl
        from test_xr_lifecycle_receipts import Sessions,Dispatcher,GRANT,audit,wait,records

        class Credentials: pass
        transport.WssTests.setUpClass.__func__(Credentials)
        self.addCleanup(transport.WssTests.tearDownClass.__func__,Credentials)
        directory=tempfile.TemporaryDirectory(prefix="xr-v4-ingress-")
        self.addCleanup(directory.cleanup)
        fsync=FsyncControl(block=2)  # Header is durable; hold the first intent.
        journal=audit.CommandAudit.for_tests(directory.name,schema=audit.SCHEMA_V2,fsync=fsync)
        self.addCleanup(journal.close,1)
        wait(lambda:journal.status()["ready"])
        host,service,_,context,permissions=host_fixture()
        dispatch=Dispatcher(host,Sessions(GRANT,"xr-client",permissions,protocol_version=4),journal=journal)
        dispatch.update()
        server=transport.WssServer(dispatch,protocol_version=4,port=0,authority="localhost:9443",
                                   origins=["https://localhost"],certificate=str(Credentials.private/"server.pem"),
                                   private_key=str(Credentials.private/"server-key.pem"))
        server.start(); self.addCleanup(server.shutdown)
        tls=ssl.create_default_context(cafile=str(Credentials.private/"ca.pem"))
        sock=tls.wrap_socket(socket.create_connection(("127.0.0.1",server.port),timeout=2),server_hostname="localhost")
        self.addCleanup(sock.close)
        self.addCleanup(fsync.release.set)
        client=transport.ClientProtocol(transport.parse_uri("wss://localhost:9443/xr-control"),
                                        origin="https://localhost",subprotocols=[subprotocol(4)],logger=transport.quiet_logger())
        request=client.connect()
        request.headers["Sec-WebSocket-Extensions"]="permessage-deflate; client_max_window_bits"
        client.send_request(request); sock.sendall(b"".join(client.data_to_send()))
        client.receive_data(sock.recv(2048)); upgrade=client.events_received()
        self.assertEqual(upgrade[0].status_code,101)
        self.assertEqual(upgrade[0].headers.get_all("Sec-WebSocket-Extensions"),[])

        def transmit(message):
            client.send_text(message.encode("utf-8")); sock.sendall(b"".join(client.data_to_send()))

        def receive(sequence):
            deadline=time.monotonic()+2; sock.settimeout(.05)
            while time.monotonic()<deadline:
                dispatch.update()
                try: data=sock.recv(2048)
                except socket.timeout: continue
                self.assertTrue(data,"TLS worker closed before its correlated receipt")
                client.receive_data(data)
                for event in client.events_received():
                    if isinstance(event,transport.Frame) and event.opcode==transport.OP_TEXT:
                        response=p.decode(bytes(event.data),server=True,version=4)
                        self.assertEqual(response.request_id,format(sequence,"032x"))
                        return response
            self.fail("No correlated v4 result before deadline")

        transmit(wire("hello",dict(grant=GRANT,client_nonce="b"*32),sequence=1,session=None))
        enrollment=receive(1); sid=enrollment.session_id
        self.assertEqual(enrollment.payload["version"],4)
        transmit(wire("select",dict(selection_id="demo",host_revision=host.revision),sequence=2,session=sid))
        selected=receive(2)
        self.assertTrue(selected.payload["status"]["prepareAllowed"])
        self.assertEqual(service.mutations,["select"])
        message=json.loads(wire("PREPARE",dict(host_revision=host.revision),sequence=3,session=sid))
        message["timestamp"]={"clock_domain":"browser_monotonic_ms","value":1}
        monotonic_before,utc_before=time.monotonic_ns(),time.time_ns()
        transmit(json.dumps(message))
        def intent_pending():
            dispatch.update()
            return fsync.entered.is_set()
        wait(intent_pending)
        self.assertEqual(service.mutations,["select"],"Service must wait for durable intent")
        fsync.release.set()
        prepared=receive(3)
        monotonic_after,utc_after=time.monotonic_ns(),time.time_ns()
        self.assertEqual(prepared.payload["command"],"PREPARE")
        self.assertTrue(prepared.payload["accepted"])
        self.assertEqual(prepared.payload["audit"],"durable")
        self.assertEqual(service.prepare_contexts,[context])
        entries=records(journal)
        self.assertEqual([entry["phase"] for entry in entries],["intent","outcome"])
        for entry in entries:
            self.assertEqual(entry["schema"],audit.SCHEMA_V2)
            self.assertEqual(entry["command"],"PREPARE")
            self.assertEqual(entry["request_sequence"],3)
            self.assertLessEqual(monotonic_before,int(entry["server_receive_monotonic_ns"]))
            self.assertLessEqual(int(entry["server_receive_monotonic_ns"]),monotonic_after)
            self.assertLessEqual(utc_before,int(entry["server_receive_utc_ns"]))
            self.assertLessEqual(int(entry["server_receive_utc_ns"]),utc_after)
        for key in ("server_receive_monotonic_ns","server_receive_utc_ns"):
            self.assertEqual(entries[0][key],entries[1][key])
        self.assertTrue(entries[1]["accepted"])
        # Replaying the same network frame must not prepare a second artifact.
        transmit(json.dumps(message))
        sock.settimeout(2)
        self.assertEqual(sock.recv(2048),b"")  # Hostile replay closes admission.
        def replay_recorded():
            dispatch.update()
            return not dispatch.lifecycle.queue
        wait(replay_recorded)
        rejected=records(journal)[-1]
        self.assertEqual(rejected["phase"],"outcome")
        self.assertFalse(rejected["accepted"])
        self.assertEqual(rejected["reason"],"replay")
        self.assertEqual(service.prepare_contexts,[context])

    def test_legacy_profiles_reject_prepare_and_preserve_shapes(self):
        for version in (1,2,3):
            message=json.loads(wire("PREPARE",{"host_revision":1})); message["version"]=version
            with self.assertRaises(p.ProtocolError): p.decode(json.dumps(message),version=version)
            self.assertNotIn("PREPARE",p.commands_for(version))
        self.assertNotIn("PREPARE",p.COMMANDS); self.assertNotIn("prepareAllowed",p.FLAGS)
        h,*_=host_fixture(); view=h.participant_status(True,p.commands_for(4))
        with self.assertRaises(p.ProtocolError): p.safe_status(view)

    def test_all_v4_responses_project_only_safe_preparation_flags(self):
        h,*_=host_fixture(); selected=select(h); execute(h,"PREPARE")
        status=h.participant_status(True,p.commands_for(4))
        self.assertEqual(set(status),p.FLAGS|{"selected_id","reason","prepareAllowed","preparing"})
        for kind,payload in (("result",selected),("result",dict(version=4,commands=sorted(p.commands_for(4)),host_revision=h.revision,status=status)),
                             ("error",dict(code="stale",host_revision=h.revision,status=status)),
                             ("result",dict(command="PREPARE",accepted=True,resulting_state="READY",reason="none",audit="durable",host_revision=h.revision,status=status))):
            raw=p.encode(kind,"xr-client","a"*32,"b"*32,2,payload,version=4)
            self.assertEqual(p.decode(raw,server=True,version=4).version,4)
            bad=copy.deepcopy(payload); bad["status"]["preparing"]=1
            with self.assertRaises(p.ProtocolError): p.encode(kind,"xr-client","a"*32,"b"*32,2,bad,version=4)
        self.assertNotIn("condition",json.dumps(status))

    def test_v4_wire_catalog_unicode_bounds_unchanged(self):
        for text in ("Notice: demo","Demo:example","Élan 🚙"):
            p.catalog_entry(dict(id="demo",label=text))
        for text in ("bad\n","\ud800","/private","https:secret","<internal>","é"*81):
            with self.assertRaises(p.ProtocolError): p.catalog_entry(dict(id="demo",label=text))
        for revision in (True,-1,2**53):
            with self.assertRaises(p.ProtocolError): p.decode(wire("PREPARE",{"host_revision":revision}),version=4)

    def test_v4_browser_offer_never_negotiates_compression(self):
        from test_xr_gateway_wss import ClientProtocol,parse_uri,quiet_logger
        from llmpda_xr_gateway.wss import server_protocol,validate_upgrade,subprotocol
        client=ClientProtocol(parse_uri("wss://localhost:9443/xr-control"),origin="https://localhost",subprotocols=[subprotocol(4)],logger=quiet_logger())
        request=client.connect(); request.headers["Sec-WebSocket-Extensions"]="permessage-deflate; client_max_window_bits"
        validate_upgrade(request,"localhost:9443",["https://localhost"],4)
        server=server_protocol(["https://localhost"],4); server.receive_data(request.serialize())
        response=server.accept(server.events_received()[0])
        self.assertEqual(response.status_code,101); self.assertEqual(response.headers.get_all("Sec-WebSocket-Extensions"),[])
        server.send_response(response); server.data_to_send()
        # RSV1 set with a masked zero-length text frame is rejected, not inflated.
        server.receive_data(b"\xc1\x80\0\0\0\0")
        self.assertEqual(server.events_received(),[])
        self.assertTrue(any(chunk and chunk[0] == 0x88 for chunk in server.data_to_send()))
        for offer in ("permessage-deflate","permessage-deflate; client_max_window_bits, permessage-deflate","x-private"):
            del request.headers["Sec-WebSocket-Extensions"]; request.headers["Sec-WebSocket-Extensions"]=offer
            with self.assertRaises(p.ProtocolError): validate_upgrade(request,"localhost:9443",["https://localhost"],4)
