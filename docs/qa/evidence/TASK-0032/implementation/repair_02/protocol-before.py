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
