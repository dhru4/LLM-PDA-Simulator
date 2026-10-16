import dataclasses
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from test_xr_lifecycle_receipts import audit, fixture, send, drain, receipt, records, wait, ReceiveClock, p


class FsyncControl:
    def __init__(self,*,block=None,fail=None):
        self.count=0; self.block=block; self.fail=fail
        self.entered=threading.Event(); self.release=threading.Event()
    def __call__(self,fd):
        self.count+=1
        if self.count==self.block:
            self.entered.set()
            if not self.release.wait(3): raise OSError("bounded injected wait")
        if self.count==self.fail: raise OSError("private synthetic disk error")
        os.fsync(fd)


def record(journal,number=1,phase="outcome",accepted=False):
    return audit.CommandRecord(journal.status()["journal_id"],number,phase,"a"*32,"START","b"*32,2,
                               "100","1730000000000000000",None if phase=="intent" else accepted,
                               None if phase=="intent" else "READY","pending" if phase=="intent" else "not_ready")


class CommandAuditTests(unittest.TestCase):
    def test_exclusive_bounded_journal_has_no_participant_or_secret_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            collision=Path(directory)/("a"*32+".ndjson"); collision.write_bytes(b"preserve")
            ids=iter(["a"*32,"b"*32])
            journal=audit.CommandAudit.for_tests(directory,id_factory=lambda:next(ids)); self.addCleanup(journal.close)
            wait(lambda:journal.status()["ready"])
            ticket=journal.submit(record(journal)); wait(lambda:journal.poll(ticket)!="pending")
            self.assertEqual(journal.close(),"clean"); self.assertEqual(collision.read_bytes(),b"preserve")
            value=records(journal)[0]
            self.assertEqual(set(value),set(audit.CommandRecord.__dataclass_fields__))
            for forbidden in ("participant","condition","grant","nonce","client_id","origin","exception","address"):
                self.assertNotIn(forbidden,json.dumps(value))
            self.assertLessEqual(len(json.dumps(value).encode()),1024)
            with self.assertRaises(ValueError): journal.submit(dict(value))
            for name,bad in (("audit_sequence",True),("audit_sequence",1025),("request_sequence",0),("command","select"),
                             ("request_id","b"*32+"\n"),("server_receive_utc_ns","1e5"),("accepted",1),
                             ("resulting_state","ARMED"),("phase","other"),("reason","private failure")):
                with self.assertRaises(ValueError): dataclasses.replace(record(journal),**{name:bad}).encoded()
            failed=audit.CommandAudit.for_tests(directory,id_factory=lambda:"a"*32)
            self.addCleanup(failed.close); wait(lambda:failed.status()["failed"])
            self.assertEqual(collision.read_bytes(),b"preserve")

    def test_intent_flush_fsync_precedes_mutation_permission(self):
        control=FsyncControl(block=2)
        d,s,o,c,g,sid,j=fixture(self,fsync=control); self.addCleanup(control.release.set)
        send(d,g,sid); started=time.monotonic(); d.update()
        self.assertLess(time.monotonic()-started,.1); wait(control.entered.is_set)
        for _ in range(3): d.update()
        self.assertEqual(s.mutations,["select"]); self.assertIsNone(d.take_reply(g))
        control.release.set(); drain(d); result,_=receipt(d,g)
        self.assertTrue(result["accepted"]); self.assertEqual(control.count,3)
        self.assertEqual([r["phase"] for r in records(j)],["intent","outcome"])

    def test_post_mutation_failure_preserves_truth_without_retry(self):
        control=FsyncControl(fail=3)
        d,s,o,c,g,sid,j=fixture(self,fsync=control); send(d,g,sid); drain(d)
        result,close=receipt(d,g)
        self.assertTrue(result["accepted"]); self.assertEqual(result["audit"],"failed")
        self.assertEqual(result["reason"],"audit_failed"); self.assertEqual(result["resulting_state"],"RUNNING")
        self.assertTrue(close); self.assertFalse(d.must_close(g))
        self.assertFalse(result["status"]["resetAllowed"])
        for _ in range(3): d.update()
        self.assertEqual(s.mutations,["select","START"])
        self.assertTrue(d.lifecycle.failed); self.assertEqual(len(d.lifecycle.failed_records),1)
        self.assertEqual(d.shutdown_audit(.1),"failed")

    def test_receive_clocks_precede_queue_delay_and_ignore_browser_clock(self):
        from test_xr_lifecycle_receipts import wire
        d,s,o,c,g,sid,j=fixture(self)
        stamp=ReceiveClock("0","1730000000123456789")
        raw=json.loads(wire("START",{"host_revision":d.host.revision},session=sid))
        raw["timestamp"]={"clock_domain":"browser_monotonic_ms","value":999999}
        c.advance(.5); d.receive(json.dumps(raw),g,receive_clock=stamp); c.advance(1.6); drain(d)
        result,_=receipt(d,g)
        self.assertFalse(result["accepted"]); self.assertEqual(result["reason"],"expired")
        value=records(j)[0]
        self.assertEqual(value["server_receive_monotonic_ns"],"0")
        self.assertEqual(value["server_receive_utc_ns"],"1730000000123456789")
        self.assertNotIn("999999",json.dumps(value)); self.assertEqual(s.mutations,["select"])

    def test_before_trial_after_reset_abort_and_no_stage_audit(self):
        for command,stage in (("START",False),("RESET",True),("ABORT",True)):
            d,s,o,c,g,sid,j=fixture(self,prepared=False,stage=stage)
            send(d,g,sid,command); drain(d); result,_=receipt(d,g)
            self.assertEqual(result["audit"],"durable")
            self.assertEqual(result["resulting_state"],"UNAVAILABLE" if not stage else "READY" if command=="RESET" else "ABORTED")
            self.assertEqual(records(j)[-1]["xr_session_id"],sid)
            self.assertNotIn("participant_id",records(j)[-1])

    def test_writer_ticket_file_limits_and_close_failure_retains_ownership(self):
        d,s,o,c,g,sid,j=fixture(self,max_attempts=1)
        send(d,g,sid); drain(d); result,_=receipt(d,g)
        self.assertTrue(result["accepted"]); self.assertEqual(result["audit"],"durable")
        self.assertFalse(result["status"]["resetAllowed"])
        with self.assertRaises(p.ProtocolError): send(d,g,sid,"RESET",sequence=3)
        self.assertEqual(s.mutations,["select","START"])
        with tempfile.TemporaryDirectory() as directory:
            control=FsyncControl(block=2)
            j=audit.CommandAudit.for_tests(directory,fsync=control); self.addCleanup(j.close)
            self.addCleanup(control.release.set); wait(lambda:j.status()["ready"])
            tickets=[j.submit(record(j,n)) for n in range(1,9)]
            with self.assertRaises(audit.AuditBusy): j.submit(record(j,9))
            wait(control.entered.is_set)
            self.assertEqual(j.close(.01),"failed"); self.assertTrue(j.status()["writer_alive"])
            control.release.set(); wait(lambda:not j.status()["writer_alive"])
            self.assertTrue(j.status()["failed"])
            self.assertLessEqual(j.status()["pending_tickets"],8)
        for options in ({"max_bytes":1},{"max_attempts":1}):
            with tempfile.TemporaryDirectory() as directory:
                j=audit.CommandAudit.for_tests(directory,**options); self.addCleanup(j.close)
                wait(lambda:j.status()["ready"] or j.status()["failed"])
                if not j.status()["failed"]:
                    ticket=j.submit(record(j)); wait(lambda:j.poll(ticket)!="pending")
                    ticket=j.submit(record(j,2)); self.assertEqual(wait(lambda:(state if (state:=j.poll(ticket))!="pending" else None)),"failed")
                self.assertTrue(j.status()["failed"])
