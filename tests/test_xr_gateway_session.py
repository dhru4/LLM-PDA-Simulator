import unittest
from test_xr_gateway_protocol import Clock, GRANT, hello, wire, p
from llmpda_xr_gateway.session import Sessions


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.sessions = Sessions(GRANT,"xr-client",{"status","START"},clock=self.clock)

    def test_authenticated_hello_deadline_permissions_and_second_client(self):
        for raw in (wire(), hello().replace(GRANT,"X"*43), hello().replace("xr-client","other")):
            with self.assertRaises(p.ProtocolError): self.sessions.enroll(p.decode(raw),0)
            self.assertIsNone(self.sessions.current)
        session = self.sessions.enroll(p.decode(hello()),0)
        with self.assertRaises(p.ProtocolError): self.sessions.enroll(p.decode(hello("c"*32)),0)
        self.assertIs(self.sessions.current,session)
        with self.assertRaises(p.ProtocolError): self.sessions.accept(p.decode(wire("ABORT",{"host_revision":0},session=session.session_id)),session.generation)
        self.assertIn(format(2,"032x"),session.ids)
        self.sessions.retire(); self.clock.advance(3)
        with self.assertRaises(p.ProtocolError): self.sessions.enroll(p.decode(hello("d"*32)),0)

    def test_request_correlation_sequences_replay_and_expiry(self):
        s = self.sessions.enroll(p.decode(hello()),0)
        message = p.decode(wire(session=s.session_id))
        self.sessions.accept(message,s.generation)
        response = p.decode(self.sessions.reply(message,s.generation,dict(host_revision=0,state="ARMED",epoch=0,selected_id=None,ready=False)),server=True)
        self.assertEqual(response.request_id,message.request_id)
        self.assertEqual(response.sequence,1)
        with self.assertRaises(p.ProtocolError): self.sessions.accept(message,s.generation)
        for sequence in range(3,257): self.sessions.accept(p.decode(wire(sequence=sequence,session=s.session_id)),s.generation)
        with self.assertRaises(p.ProtocolError): self.sessions.accept(p.decode(wire(sequence=257,session=s.session_id)),s.generation)
        self.clock.advance(900)
        self.assertFalse(self.sessions.valid(s.generation))
        with self.assertRaises(p.ProtocolError): self.sessions.accept(message,s.generation)

    def test_reconnect_uses_new_session_without_resending_mutations(self):
        first = self.sessions.enroll(p.decode(hello()),0)
        command = p.decode(wire("START",{"host_revision":0},session=first.session_id))
        self.sessions.accept(command,first.generation)
        self.sessions.retire(first.generation)
        second = self.sessions.enroll(p.decode(hello("c"*32)),0)
        self.assertNotEqual(first.session_id,second.session_id)
        self.assertEqual(len(second.ids),1)
        with self.assertRaises(p.ProtocolError): self.sessions.accept(command,second.generation)
        self.sessions.retire()
        with self.assertRaises(p.ProtocolError): self.sessions.enroll(p.decode(hello()),0)
        self.sessions.close(); self.assertEqual(self.sessions.grant,"")
