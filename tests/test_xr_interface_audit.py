import dataclasses
import json
from pathlib import Path
import tempfile
import unittest
from test_xr_interface_preparation import (fixture,send,receipt,enroll,drain,records,wait,audit,p,ReceiveClock)
from test_xr_command_audit import FsyncControl,record


class InterfaceAuditTests(unittest.TestCase):
    def test_schema1_rejects_prepare_and_schema2_is_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            one=audit.CommandAudit.for_tests(directory); two=audit.CommandAudit.for_tests(directory,schema=audit.SCHEMA_V2)
            self.addCleanup(one.close); self.addCleanup(two.close)
            wait(lambda:one.status()["ready"] and two.status()["ready"])
            with self.assertRaises(ValueError): dataclasses.replace(record(one),command="PREPARE").encoded()
            item=dataclasses.replace(record(two),command="PREPARE",schema=audit.SCHEMA_V2)
            ticket=two.submit(item); wait(lambda:two.poll(ticket)!="pending")
            with self.assertRaises(ValueError): two.submit(record(two,2))
            with self.assertRaises(ValueError): one.submit(item)
            self.assertEqual(json.loads(Path(one.status()["path"]).read_text().splitlines()[0])["schema"],audit.SCHEMA)
            self.assertEqual(json.loads(Path(two.status()["path"]).read_text().splitlines()[0])["schema"],audit.SCHEMA_V2)
            for invalid in (None,True,2,"unknown"):
                with self.assertRaises(ValueError): audit.CommandAudit.for_tests(directory,schema=invalid)
            self.assertEqual(one.close(),"clean"); self.assertEqual(two.close(),"clean")

    def test_prepare_intent_and_outcome_use_actual_receive_clocks(self):
        control=FsyncControl(block=2); d,s,o,c,g,sid,j=fixture(self,fsync=control); self.addCleanup(control.release.set)
        stamp=ReceiveClock("0","1730000000123456789")
        send(d,g,sid,stamp=stamp); d.update(); wait(control.entered.is_set)
        self.assertEqual(s.prepare_contexts,[])
        control.release.set(); drain(d); result,_=receipt(d,g)
        self.assertTrue(result["accepted"]); self.assertEqual(result["command"],"PREPARE")
        values=records(j); self.assertEqual([v["phase"] for v in values],["intent","outcome"])
        self.assertTrue(all(v["schema"]==audit.SCHEMA_V2 and v["server_receive_monotonic_ns"]=="0" and
                            v["server_receive_utc_ns"]==stamp.utc_ns for v in values))

    def test_prepare_admitted_denials_survive_disconnect_invalidation_shutdown(self):
        for action in ("disconnect","stage","shutdown","permission","expiry"):
            d,s,o,c,g,sid,j=fixture(self,permissions=p.commands_for(4)-{"PREPARE"} if action=="permission" else None)
            send(d,g,sid)
            if action=="disconnect": d.invalidate()
            if action=="stage": o[1]=object()
            if action=="expiry": c.advance(2.1)
            if action=="shutdown": self.assertEqual(d.shutdown_audit(1),"clean")
            else: drain(d)
            self.assertEqual(s.prepare_contexts,[])
            value=records(j)[-1]; self.assertEqual(value["phase"],"outcome"); self.assertFalse(value["accepted"])
            self.assertEqual(value["command"],"PREPARE"); self.assertEqual(value["xr_session_id"],sid)

    def test_prepare_prewrite_failure_has_zero_call(self):
        d,s,o,c,g,sid,j=fixture(self,fsync=FsyncControl(fail=2)); send(d,g,sid); drain(d)
        result,close=receipt(d,g)
        self.assertFalse(result["accepted"]); self.assertEqual(result["audit"],"failed"); self.assertTrue(close)
        self.assertEqual(s.prepare_contexts,[]); self.assertEqual(d.shutdown_audit(.1),"failed")

    def test_prepare_postwrite_failure_preserves_actual_outcome_and_quarantine(self):
        d,s,o,c,g,sid,j=fixture(self,fsync=FsyncControl(fail=3)); send(d,g,sid); drain(d)
        result,close=receipt(d,g)
        self.assertTrue(result["accepted"]); self.assertEqual(result["audit"],"failed"); self.assertTrue(close)
        self.assertEqual(result["resulting_state"],"READY"); self.assertFalse(result["status"]["prepareAllowed"])
        self.assertEqual(len(s.prepare_contexts),1); d.invalidate(); g,sid=enroll(d,"c"*32)
        with self.assertRaises(p.ProtocolError): send(d,g,sid)
        d.update(); self.assertEqual(len(s.prepare_contexts),1)
        self.assertEqual(d.shutdown_audit(.1),"failed"); self.assertEqual(len(d.lifecycle.failed_records),1)

    def test_v4_registry_eviction_never_reopens_failed_owner(self):
        from test_xr_lifecycle_session_cleanup import OwnershipSettings
        from test_xr_gateway_lifecycle import extension_module,Server,Subscription,LifecycleTests
        settings=OwnershipSettings(); store=audit.XrAuditOwnership.for_tests(settings)
        module=extension_module(); config=dict(LifecycleTests().config(),protocol_version=4)
        with tempfile.TemporaryDirectory() as directory:
            def factory(*,schema):
                self.assertEqual(schema,audit.SCHEMA_V2)
                value=audit.CommandAudit.for_tests(directory,schema=schema,fsync=FsyncControl(fail=1))
                self.addCleanup(value.close); wait(lambda:value.status()["failed"]); return value
            owner=module.GatewayOwner(config,lambda:(None,None),lambda _:Subscription(),server_factory=Server,
                                      audit_factory=factory,ownership_store=store)
            with self.assertRaises(p.ProtocolError): owner.shutdown()
            self.assertEqual(store.status().disposition,"quarantined")
            orphan=audit.XrAuditOwnership.for_tests(settings)
            self.assertEqual(orphan.status().disposition,"orphaned")
            with self.assertRaises(p.ProtocolError):
                module.GatewayOwner(config,lambda:(None,None),lambda _:self.fail("replacement callback"),
                                    server_factory=lambda *a,**k:self.fail("replacement listener"),
                                    audit_factory=lambda **k:self.fail("replacement journal"),ownership_store=orphan)
