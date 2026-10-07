"""Focused v3 fixtures; all simulator facts use accepted public-service fixtures."""
import copy
import json
from pathlib import Path
import tempfile
import time
import unittest
from test_xr_participant_projection import Service, bundle, p, CONTEXT, RuntimeState
from test_xr_gateway_protocol import Clock, GRANT, ROOT
from _bootstrap import import_pure
audit=import_pure("xr_command_audit")
from llmpda_xr_gateway.host import Host
from llmpda_xr_gateway.session import Sessions
from llmpda_xr_gateway.dispatcher import Dispatcher
from llmpda_xr_gateway.lifecycle import ReceiveClock, resulting_state


def wait(predicate,timeout=2):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        result=predicate()
        if result: return result
        time.sleep(.002)
    raise AssertionError("bounded operation did not complete")


def wire(kind="status",payload=None,*,sequence=2,session="a"*32,version=3,request=None):
    return json.dumps(dict(version=version,type=kind,client_id="xr-client",session_id=session,
                           request_id=request or format(sequence,"032x"),sequence=sequence,payload=payload or {}))


def enroll(d,nonce="b"*32):
    g=d.receive(wire("hello",dict(grant=GRANT,client_nonce=nonce),sequence=1,session=None),upgraded_at=d.clock())
    d.take_reply(g)
    return g,d.sessions.current.session_id


def fixture(case,*,prepared=True,permissions=None,fsync=None,stage=True,**journal_options):
    directory=tempfile.TemporaryDirectory(prefix="xr-audit-"); case.addCleanup(directory.cleanup)
    if fsync is not None: journal_options["fsync"]=fsync
    journal=audit.CommandAudit.for_tests(directory.name,**journal_options)
    case.addCleanup(journal.close,1)
    wait(lambda:journal.status()["ready"] or journal.status()["failed"])
    service=Service(); owner=[service,object()]; context=copy.deepcopy(CONTEXT)
    host=Host(lambda:tuple(owner),protocol_version=3)
    if stage:
        host.bind_host(service,owner[1],[bundle()],lambda _:copy.deepcopy(context),lambda:p.COMMANDS)
        host.execute(p.decode(wire("select",dict(selection_id="demo",host_revision=host.revision)),version=3),session_valid=True,session_permissions=p.COMMANDS)
        if prepared: service.prepare_locally(); host.observe()
    else: owner[:]=[None,None]
    clock=Clock(); sessions=Sessions(GRANT,"xr-client",p.COMMANDS if permissions is None else permissions,clock=clock,protocol_version=3)
    d=Dispatcher(host,sessions,clock=clock,journal=journal); d.update()
    generation,sid=enroll(d)
    return d,service,owner,clock,generation,sid,journal


def send(d,g,sid,kind="START",*,sequence=2,payload=None,stamp=None,request=None):
    if payload is None: payload={"host_revision":d.host.revision}
    stamp=stamp or ReceiveClock(str(int(d.clock()*1e9)),"1730000000000000000")
    return d.receive(wire(kind,payload,sequence=sequence,session=sid,request=request),g,receive_clock=stamp)


def drain(d):
    def progress(): d.update(); return not d.lifecycle.queue
    wait(progress)


def receipt(d,g):
    reply=d.take_reply(g)
    if reply is None: raise AssertionError("missing correlated receipt")
    return p.decode(reply.wire,server=True,version=3).payload,reply.close


def records(journal):
    return [json.loads(line) for line in Path(journal.status()["path"]).read_text().splitlines()][1:]


class LifecycleReceiptTests(unittest.TestCase):
    def test_v1_v2_exact_contracts_and_v3_pin(self):
        from test_xr_gateway_protocol import wire as v1wire
        from test_xr_participant_projection import wire as v2wire
        for version,raw in ((1,v1wire()),(2,v2wire()),(3,wire())):
            self.assertEqual(p.decode(raw,version=version).version,version)
            for other in (1,2,3):
                if other!=version:
                    with self.assertRaises(p.ProtocolError): p.decode(raw,version=other)
        d,s,o,c,g,sid,j=fixture(self)
        with self.assertRaises(p.ProtocolError): d.host.execute(p.decode(wire("START",{"host_revision":d.host.revision}),version=3),session_valid=True,session_permissions=p.COMMANDS)
        self.assertEqual(s.mutations,["select"])
        from test_xr_gateway_lifecycle import extension_module
        import test_xr_gateway_lifecycle as legacy
        module=extension_module(); config=legacy.LifecycleTests().config()
        with tempfile.TemporaryDirectory(prefix="xr-v3-config-") as directory:
            path=Path(directory)/"config.json"; certificate=Path(directory)/"cert.pem"
            certificate.write_text("synthetic")
            config.update(certificate=str(certificate),private_key=str(certificate))
            for version in (None,1,2,3,True,False,3.0,"3"):
                config.pop("protocol_version",None)
                if version is not None: config["protocol_version"]=version
                path.write_text(json.dumps(config))
                if version is None or type(version) is int and version in (1,2):
                    self.assertEqual(module.load_config(path).get("protocol_version",1),1 if version is None else version)
                else:
                    with self.assertRaises(p.ProtocolError): module.load_config(path)
                if type(version) is int and version==3:
                    self.assertEqual(module.load_config(path,expected_version=3)["protocol_version"],3)
                else:
                    with self.assertRaises(p.ProtocolError): module.load_config(path,expected_version=3)
            config["protocol_version"]=3; path.write_text(json.dumps(config))
            for pin in (1,2,True,False,3.0,"3",4):
                with self.assertRaises(p.ProtocolError): module.load_config(path,expected_version=pin)

    def test_command_receipt_matches_actual_service_and_terminal_observation(self):
        d,s,o,c,g,sid,j=fixture(self)
        send(d,g,sid); drain(d); result,close=receipt(d,g)
        self.assertEqual((result["command"],result["accepted"],result["resulting_state"],result["audit"]),("START",True,"RUNNING","durable"))
        self.assertFalse(close); self.assertEqual(s.mutations,["select","START"])
        s.trial="COMPLETE"; s.active=False; d.update()
        self.assertEqual(resulting_state(d.host.participant_observation),"COMPLETED")
        send(d,g,sid,"START",sequence=3); drain(d); result,_=receipt(d,g)
        self.assertFalse(result["accepted"]); self.assertEqual(result["resulting_state"],"COMPLETED")
        send(d,g,sid,"RESET",sequence=4); drain(d); result,close=receipt(d,g)
        self.assertTrue(close); self.assertTrue(result["accepted"]); self.assertEqual(result["resulting_state"],"READY")
        self.assertEqual([r["accepted"] for r in records(j) if r["phase"]=="outcome"],[True,False,True])

    def test_all_v3_responses_remain_safe_and_correlated(self):
        d,s,o,c,g,sid,j=fixture(self,prepared=False)
        send(d,g,sid); drain(d); result,close=receipt(d,g)
        self.assertFalse(result["accepted"]); self.assertEqual(result["reason"],"not_ready"); self.assertFalse(close)
        self.assertEqual(set(result),{"command","accepted","resulting_state","reason","audit","host_revision","status"})
        for field in ("exception","path","participant_id","clock","epoch","grant","condition"):
            with self.assertRaises(p.ProtocolError): p.encode("result","xr-client",sid,"c"*32,1,dict(result,**{field:"secret"}),version=3)
        for version in (1,2):
            with self.assertRaises(p.ProtocolError): p.encode("result","xr-client",sid,"c"*32,1,dict(result),version=version)
        self.assertNotIn("internal",json.dumps(dict(result)))

    def test_receipt_types_codes_clock_and_size_bounds(self):
        d,s,o,c,g,sid,j=fixture(self); send(d,g,sid); drain(d); result,_=receipt(d,g)
        for key,value in (("accepted",1),("command","select"),("audit","pending"),("resulting_state","ARMED"),("reason","raw exception")):
            with self.assertRaises(p.ProtocolError): p.encode("result","xr-client",sid,"c"*32,1,dict(result,**{key:value}),version=3)
        for value in (1,True,"-1","1.0","1e3","1"*21,"1\n"):
            with self.assertRaises(p.ProtocolError): ReceiveClock(value,"0")
        ReceiveClock("0","9"*20)
        raw=p.encode("result","xr-client",sid,"c"*32,1,dict(result),version=3)
        self.assertLessEqual(len(raw.encode()),2048)
        self.assertLessEqual(len(json.dumps(dict(result)).encode()),1024)
