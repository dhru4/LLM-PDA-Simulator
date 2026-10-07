import json
import unittest
from test_xr_lifecycle_receipts import fixture, send, drain, receipt, records, enroll, wire, ReceiveClock, wait, p
from test_xr_command_audit import FsyncControl


class LifecycleDispatcherTests(unittest.TestCase):
    def test_authenticated_replay_permission_rate_and_session_denials_are_audited(self):
        for denial in ("permission","replay","session","rate"):
            d,s,o,c,g,sid,j=fixture(self,permissions={"status"} if denial=="permission" else None)
            if denial=="replay":
                send(d,g,sid); drain(d); receipt(d,g)
                send(d,g,sid)
            elif denial=="session": send(d,g,"f"*32)
            elif denial=="rate":
                d.rate.tokens=0; send(d,g,sid)
            else: send(d,g,sid)
            drain(d)
            result=records(j)[-1]
            self.assertFalse(result["accepted"])
            self.assertEqual(result["reason"],{"permission":"unauthorized","replay":"replay","session":"unauthorized","rate":"limit"}[denial])
            self.assertEqual(result["xr_session_id"],sid)
            self.assertEqual(s.mutations.count("START"),1 if denial=="replay" else 0)
            if denial!="permission": self.assertTrue(d.must_close(g))
            d.invalidate(); self.assertEqual(d.lifecycle.force_close,set())

    def test_ttl_revision_and_disconnect_during_intent_never_execute(self):
        for change in ("ttl","revision","disconnect"):
            control=FsyncControl(block=2)
            d,s,o,c,g,sid,j=fixture(self,fsync=control); self.addCleanup(control.release.set)
            send(d,g,sid); d.update(); wait(control.entered.is_set)
            if change=="ttl": c.advance(2)
            if change=="revision": s.prepare_locally()
            if change=="disconnect": d.invalidate()
            control.release.set(); drain(d)
            self.assertEqual(s.mutations,["select"])
            outcome=records(j)[-1]
            self.assertEqual(outcome["phase"],"outcome"); self.assertFalse(outcome["accepted"])
            self.assertEqual(outcome["reason"],{"ttl":"expired","revision":"stale","disconnect":"cancelled"}[change])
            self.assertEqual(outcome["request_id"],records(j)[0]["request_id"])

    def test_overload_reserves_denial_closes_and_preserves_admitted_records(self):
        d,s,o,c,g,sid,j=fixture(self)
        for number in range(2,34):
            c.advance(.07); send(d,g,sid,sequence=number)
        c.advance(.07); send(d,g,sid,sequence=34)
        self.assertEqual(len(d.lifecycle.queue),33); self.assertEqual(d.lifecycle.reserved,1)
        self.assertTrue(d.must_close(g))
        with self.assertRaises(p.ProtocolError): send(d,g,sid,sequence=35)
        d.invalidate(); g2,sid2=enroll(d,"c"*32); send(d,g2,sid2)
        self.assertEqual(len(d.lifecycle.queue),34); self.assertEqual(d.lifecycle.reserved,2)
        d.invalidate(); g3,sid3=enroll(d,"d"*32)
        with self.assertRaises(p.ProtocolError): send(d,g3,sid3)
        self.assertEqual(d.lifecycle.attempts,34)
        drain(d); values=records(j)
        self.assertEqual(len(values),34); self.assertEqual([r["audit_sequence"] for r in values],list(range(1,35)))
        self.assertTrue(all(r["accepted"] is False for r in values)); self.assertEqual(s.mutations,["select"])
        self.assertEqual(d.lifecycle.reserved,0); self.assertGreater(d.lifecycle.dropped,0)

    def test_pending_reset_abort_and_stage_invalidation_convert_to_cancelled(self):
        for command in ("RESET","ABORT"):
            d,s,o,c,g,sid,j=fixture(self); send(d,g,sid,command)
            send(d,g,sid,"START",sequence=3); drain(d)
            outcomes=[r for r in records(j) if r["phase"]=="outcome"]
            self.assertEqual([(r["command"],r["accepted"],r["reason"]) for r in outcomes],[(command,True,"none"),("START",False,"cancelled")])
            self.assertEqual(s.mutations,["select",command])
        control=FsyncControl(block=2)
        d,s,o,c,g,sid,j=fixture(self,fsync=control); self.addCleanup(control.release.set)
        send(d,g,sid); d.update(); wait(control.entered.is_set)
        o[:]=[None,None]; d.update(); control.release.set(); drain(d)
        self.assertEqual(records(j)[-1]["resulting_state"],"UNAVAILABLE")
        self.assertEqual(records(j)[-1]["reason"],"cancelled"); self.assertEqual(s.mutations,["select"])

    def test_exactly_one_service_mutation_after_durable_intent(self):
        d,s,o,c,g,sid,j=fixture(self)
        send(d,g,sid); send(d,g,sid,"RESET",sequence=3)
        drain(d)
        self.assertEqual(s.mutations,["select","START"])
        outcomes=[r for r in records(j) if r["phase"]=="outcome"]
        self.assertEqual([r["accepted"] for r in outcomes],[True,False])
        self.assertEqual(outcomes[-1]["reason"],"stale")
        for _ in range(10): d.update()
        self.assertEqual(s.mutations.count("START"),1)

    def test_untrusted_malformed_bytes_are_counters_not_audit_payloads(self):
        d,s,o,c,g,sid,j=fixture(self)
        for raw in (b"\xff",b" "*2049,'{"type":"exec","payload":"secret"}',wire("gaze"),wire().replace('"version": 3','"version": 2')):
            with self.assertRaises(p.ProtocolError): d.receive(raw,g,receive_clock=ReceiveClock("0","0"))
        self.assertEqual(d.lifecycle.attempts,0); self.assertEqual(records(j),[])
        self.assertEqual(s.mutations,["select"])
        with self.assertRaises(p.ProtocolError): d.receive(wire("START",{"host_revision":d.host.revision}),None,upgraded_at=0,receive_clock=ReceiveClock("0","0"))
        self.assertEqual(d.lifecycle.attempts,0)
