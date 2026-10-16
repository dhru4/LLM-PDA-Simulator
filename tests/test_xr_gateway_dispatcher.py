import unittest
from test_xr_gateway_protocol import Clock, GRANT, hello, wire, p
from test_xr_gateway_host import fixture, select
from llmpda_xr_gateway.dispatcher import Dispatcher
from llmpda_xr_gateway.session import Sessions


class DispatcherTests(unittest.TestCase):
    def setup_gateway(self):
        host,service,owner,context,permissions=fixture()
        clock=Clock(); sessions=Sessions(GRANT,"xr-client",p.COMMANDS,clock=clock)
        dispatch=Dispatcher(host,sessions,clock=clock)
        generation=dispatch.receive(hello(),upgraded_at=0)
        dispatch.take_reply(generation)
        return dispatch,service,clock,generation,sessions.current.session_id

    def test_queue_rate_ttl_and_update_work_bounds(self):
        d,s,c,g,sid=self.setup_gateway()
        for n in range(2,7): d.receive(wire(sequence=n,session=sid),g)
        d.update(); self.assertEqual(d.outgoing.qsize(),4)
        self.assertEqual(d.incoming.qsize()+int(d.pending is not None),1)
        self.assertEqual(s.mutations,[])
        c.advance(3); d.update()
        responses=[p.decode(d.take_reply(g).wire,server=True) for _ in range(5)]
        self.assertEqual(responses[-1].payload["code"],"expired")
        self.assertEqual(s.mutations,[])
        d,s,c,g,sid=self.setup_gateway()
        for n in range(2,34):
            c.advance(.07); d.receive(wire(sequence=n,session=sid),g)
        c.advance(.07)
        with self.assertRaises(p.ProtocolError): d.receive(wire(sequence=34,session=sid),g)
        self.assertFalse(d.sessions.valid(g)); self.assertEqual(s.mutations,[])
        d,s,c,g,sid=self.setup_gateway()
        for n in range(2,9): d.receive(wire(sequence=n,session=sid),g)
        with self.assertRaises(p.ProtocolError): d.receive(wire(sequence=9,session=sid),g)
        self.assertEqual(s.mutations,[])
        # Unauthenticated second clients cannot consume the admitted client's bucket.
        d,s,c,g,sid=self.setup_gateway()
        for _ in range(20):
            with self.assertRaises(p.ProtocolError): d.receive(hello("c"*32),upgraded_at=0)
        self.assertTrue(d.sessions.valid(g)); self.assertEqual(s.mutations,[])

    def test_revision_rechecked_at_dispatch_and_reset_invalidates_pending(self):
        d,s,c,g,sid=self.setup_gateway(); select(d.host); s.prepare_locally(); d.update()
        rev=d.host.revision
        d.receive(wire("START",{"host_revision":rev},session=sid),g)
        s.prepare_locally(); d.update()
        reply=p.decode(d.take_reply(g).wire,server=True)
        self.assertEqual(reply.payload["code"],"stale"); self.assertEqual(s.mutations,["select"])
        d.receive(wire("RESET",{"host_revision":d.host.revision},sequence=3,session=sid),g)
        d.receive(wire("START",{"host_revision":d.host.revision},sequence=4,session=sid),g)
        d.update(); result=d.take_reply(g)
        self.assertTrue(result.close); self.assertEqual(s.mutations,["select","RESET"])
        d.receive(wire("ABORT",{"host_revision":d.host.revision},sequence=5,session=sid),g)
        d.update(); self.assertEqual(s.mutations,["select","RESET"])
        self.assertEqual(d.incoming.qsize(),0)
