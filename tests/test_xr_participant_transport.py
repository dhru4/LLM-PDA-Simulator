import threading
import unittest
from test_xr_participant_projection import fixture, ready, wire, p, select
from test_xr_gateway_protocol import Clock, GRANT, hello as v1hello
from llmpda_xr_gateway.session import Sessions
from llmpda_xr_gateway.dispatcher import Dispatcher


def hello(nonce="b"*32):
    return wire("hello",dict(grant=GRANT,client_nonce=nonce),sequence=1,session=None)


def gateway(permissions=None):
    host,service,owner,context,policy=ready(); clock=Clock()
    sessions=Sessions(GRANT,"xr-client",p.COMMANDS if permissions is None else permissions,clock=clock,protocol_version=2)
    dispatch=Dispatcher(host,sessions,clock=clock)
    generation=dispatch.receive(hello(),upgraded_at=0); dispatch.take_reply(generation)
    return dispatch,service,owner,clock,generation,sessions.current.session_id


class ParticipantTransportTests(unittest.TestCase):
    def test_subprotocol_envelope_and_session_cannot_mix_or_downgrade(self):
        # Reuse the accepted pinned dependency discovery, not its test classes.
        import test_xr_gateway_wss as legacy_wss
        from llmpda_xr_gateway.wss import subprotocol, server_protocol, validate_upgrade, quiet_logger
        from websockets.client import ClientProtocol
        from websockets.uri import parse_uri
        self.assertEqual(subprotocol(),"llmpda.xr.control.v1")
        self.assertEqual(subprotocol(2),"llmpda.xr.control.v2")
        for offered in ([subprotocol(2)],[subprotocol(1)],[subprotocol(1),subprotocol(2)]):
            client=ClientProtocol(parse_uri("wss://localhost:9443/xr-control"),origin="https://localhost",subprotocols=offered,logger=quiet_logger())
            request=client.connect(); server=server_protocol(["https://localhost"],2)
            server.receive_data(request.serialize()); event=server.events_received()[0]
            if len(offered)==1 and offered[0]==subprotocol(2):
                validate_upgrade(event,"localhost:9443",["https://localhost"],2)
                self.assertEqual(server.accept(event).status_code,101)
            else:
                with self.assertRaises(p.ProtocolError): validate_upgrade(event,"localhost:9443",["https://localhost"],2)
        sessions=Sessions(GRANT,"xr-client",p.COMMANDS,clock=Clock(),protocol_version=2)
        with self.assertRaises(p.ProtocolError): sessions.enroll(p.decode(v1hello()),0)
        d,s,o,c,g,sid=gateway()
        self.assertEqual(d.sessions.current.protocol_version,2)
        with self.assertRaises(p.ProtocolError): d.receive(v1hello(),upgraded_at=0)
        with self.assertRaises(p.ProtocolError): d.sessions.accept(p.decode(__import__('test_xr_gateway_protocol').wire(session=sid)),g)
        self.assertEqual(s.mutations,["select"])

    def test_v2_permissions_replay_queue_and_closing_results(self):
        d,s,o,c,g,sid=gateway({"status","RESET"})
        d.receive(wire("START",{"host_revision":d.host.revision},session=sid),g)
        reply=p.decode(d.take_reply(g).wire,server=True,version=2)
        self.assertEqual(reply.payload["code"],"unauthorized"); self.assertFalse(reply.payload["status"]["startAllowed"])
        raw=wire("status",{},sequence=3,session=sid); d.receive(raw,g)
        with self.assertRaises(p.ProtocolError): d.receive(raw,g)
        d.update(); d.take_reply(g)
        d.receive(wire("RESET",{"host_revision":d.host.revision},sequence=4,session=sid),g)
        d.receive(wire("status",{},sequence=5,session=sid),g)
        d.update(); receipt=d.take_reply(g)
        self.assertTrue(receipt.close); result=p.decode(receipt.wire,server=True,version=2)
        self.assertEqual(result.payload["outcome"],"reset"); self.assertIsNone(result.payload["status"]["selected_id"])
        self.assertEqual(d.incoming.qsize(),0); self.assertEqual(s.mutations,["select","RESET"])
        d,s,o,c,g,sid=gateway()
        for n in range(2,7): d.receive(wire(sequence=n,session=sid),g)
        d.update(); self.assertEqual(d.outgoing.qsize(),4)
        c.advance(3); d.update()
        replies=[p.decode(d.take_reply(g).wire,server=True,version=2) for _ in range(5)]
        self.assertEqual(replies[-1].payload["code"],"expired")

    def test_v2_error_projection_uses_cached_owner_snapshot(self):
        d,s,o,c,g,sid=gateway({"status"}); owner_thread=threading.get_ident()
        count=len(s.read_threads); errors=[]
        def worker():
            try: d.receive(wire("START",{"host_revision":d.host.revision},session=sid),g)
            except Exception as exc: errors.append(exc)
        thread=threading.Thread(target=worker); thread.start(); thread.join()
        self.assertEqual(errors,[]); self.assertEqual(len(s.read_threads),count)
        self.assertEqual(set(s.read_threads),{owner_thread})
        reply=p.decode(d.take_reply(g).wire,server=True,version=2)
        self.assertEqual(reply.payload["code"],"unauthorized")
        p.safe_status(dict(reply.payload["status"]))
