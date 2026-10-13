"""V4 preparation fixtures use the actual repository RuntimeState/RuntimeStatus."""
import copy
import json
import tempfile
import unittest
from test_xr_lifecycle_receipts import (Host, Sessions, Dispatcher, ReceiveClock, Clock, GRANT,
                                       audit, wait, records, drain, wire as old_wire)
from test_xr_participant_projection import Service as BaseService, bundle, CONTEXT, RuntimeState, p


def wire(kind="status", payload=None, **kwargs):
    return old_wire(kind, payload, version=4, **kwargs)


class PreparationService(BaseService):
    def __init__(self):
        super().__init__()
        self.context={}
        self.prepare_contexts=[]
        self.prepare_result="PREPARED"
    def prepare_warning(self, context):
        self.mutations.append("PREPARE"); self.prepare_contexts.append(copy.deepcopy(context))
        if self.prepare_result=="exception": raise RuntimeError("private operator detail")
        self.context=copy.deepcopy(context)
        if self.prepare_result=="PREPARED": self.prepare_locally()
        else: self.prepared=self.prepare_result; self.generation+=1
        return self.preparation_status()


def host_fixture(**bundle_options):
    service=PreparationService(); owner=[service,object()]; approved=bundle(**bundle_options)
    context=json.loads(approved.context_json); permissions=set(p.commands_for(4))
    host=Host(lambda:tuple(owner),protocol_version=4)
    host.bind_host(service,owner[1],[approved],lambda _:copy.deepcopy(context),lambda:permissions)
    host.audit_ready=True
    return host,service,owner,context,permissions


def execute(host,kind,payload=None):
    if payload is None: payload={"host_revision":host.revision}
    return host.execute(p.decode(wire(kind,payload),version=4),session_valid=True,
                        session_permissions=p.commands_for(4),audit_permitted=True)


def select(host):
    return execute(host,"select",dict(selection_id="demo",host_revision=host.revision))


def fixture(case,*,select_first=True,fsync=None,permissions=None,**bundle_options):
    host,service,owner,context,policy=host_fixture(**bundle_options)
    if select_first: select(host)
    directory=tempfile.TemporaryDirectory(prefix="xr4-audit-"); case.addCleanup(directory.cleanup)
    options={} if fsync is None else {"fsync":fsync}
    journal=audit.CommandAudit.for_tests(directory.name,schema=audit.SCHEMA_V2,**options)
    case.addCleanup(journal.close,1); wait(lambda:journal.status()["ready"] or journal.status()["failed"])
    clock=Clock(); sessions=Sessions(GRANT,"xr-client",policy if permissions is None else permissions,clock=clock,protocol_version=4)
    dispatch=Dispatcher(host,sessions,clock=clock,journal=journal); dispatch.update()
    generation,sid=enroll(dispatch)
    return dispatch,service,owner,clock,generation,sid,journal


def enroll(dispatch,nonce="b"*32):
    generation=dispatch.receive(wire("hello",dict(grant=GRANT,client_nonce=nonce),sequence=1,session=None),upgraded_at=dispatch.clock())
    response=p.decode(dispatch.take_reply(generation).wire,server=True,version=4)
    p.safe_status(response.payload["status"],4)
    return generation,dispatch.sessions.current.session_id


def send(dispatch,generation,sid,kind="PREPARE",*,sequence=2,payload=None,stamp=None):
    stamp=stamp or ReceiveClock(str(int(dispatch.clock()*1e9)),"1730000000000000000")
    return dispatch.receive(wire(kind,payload or {"host_revision":dispatch.host.revision},sequence=sequence,session=sid),
                            generation,receive_clock=stamp)


def receipt(dispatch,generation):
    reply=dispatch.take_reply(generation)
    if reply is None: raise AssertionError("missing receipt")
    return p.decode(reply.wire,server=True,version=4).payload,reply.close


class InterfacePreparationTests(unittest.TestCase):
    def test_empty_coherent_selection_needs_no_seed(self):
        h,s,*_=host_fixture()
        self.assertEqual(h.snapshot["state"],"EMPTY"); self.assertEqual(s.mutations,[])
        self.assertFalse(h.participant_status(True,p.commands_for(4))["prepareAllowed"])
        result=select(h)
        self.assertEqual(s.mutations,["select"]); self.assertEqual(s.context,{})
        self.assertEqual(result["status"]["selected_id"],"demo")
        self.assertTrue(result["status"]["prepareAllowed"]); self.assertFalse(result["status"]["startAllowed"])

    def test_prepare_uses_exact_selected_server_context_once(self):
        h,s,_,context,_=host_fixture(); select(h); execute(h,"PREPARE")
        self.assertEqual(s.prepare_contexts,[context]); self.assertEqual(s.mutations,["select","PREPARE"])
        self.assertTrue(h.participant_status(True,p.commands_for(4))["startAllowed"])
        with self.assertRaises(p.ProtocolError): execute(h,"PREPARE")
        self.assertEqual(len(s.prepare_contexts),1)
        select(h); execute(h,"PREPARE"); self.assertEqual(len(s.prepare_contexts),2)

    def test_prepare_rejects_stale_source_context_mode_or_ack(self):
        for change in ("revision","source","context","mode","ack","backend","scene","stage","closed"):
            h,s,owner,context,_=host_fixture(warning_acknowledged=change!="ack"); select(h)
            revision=h.revision
            if change=="source": s.sources["scenario"]["changed"]=True
            if change=="context": context["session_id"]="changed"
            if change=="mode": s.runtime_mode=None
            if change=="backend": s.backend="unavailable"
            if change=="scene": s.scene="unavailable"
            if change=="stage": owner[1]=object()
            if change=="closed": s.closed=True
            h.observe()
            with self.subTest(change=change),self.assertRaises(p.ProtocolError):
                execute(h,"PREPARE",{"host_revision":revision-1 if change=="revision" else h.revision})
            self.assertEqual(s.prepare_contexts,[])

    def test_prepare_denies_running_live_external_pending_and_repeat(self):
        for mode in ("running","live","pending","failed","exception"):
            h,s,*_=host_fixture(warning_execution_mode="LIVE_EXTERNAL" if mode=="live" else "PREPARED"); select(h)
            if mode=="running": s.state=RuntimeState.RUNNING; s.trial="AUTOMATED_DRIVING"; s.active=True
            if mode=="pending": s.prepared="PREPARING"
            if mode in {"failed","exception"}: s.prepare_result="FAILED" if mode=="failed" else "exception"
            h.observe()
            with self.subTest(mode=mode),self.assertRaises(p.ProtocolError): execute(h,"PREPARE")
            calls=len(s.prepare_contexts)
            with self.assertRaises(p.ProtocolError): execute(h,"PREPARE")
            self.assertEqual(len(s.prepare_contexts),calls)

    def test_start_requires_current_finished_artifact_after_prepare(self):
        h,s,*_=host_fixture(); select(h); s.prepare_result="PREPARING"; execute(h,"PREPARE")
        view=h.participant_status(True,p.commands_for(4)); self.assertTrue(view["preparing"]); self.assertFalse(view["startAllowed"])
        with self.assertRaises(p.ProtocolError): execute(h,"START")
        s.prepare_locally(); h.observe(); execute(h,"START")
        self.assertEqual(s.mutations,["select","PREPARE","START"])
        h,s,*_=host_fixture(); select(h); execute(h,"PREPARE"); s.context["session_id"]="wrong"; h.observe()
        with self.assertRaises(p.ProtocolError): execute(h,"START")

    def test_reset_abort_stage_loss_and_reconnect_never_prepare_or_start(self):
        for action in ("RESET","ABORT","stage","reconnect"):
            d,s,o,c,g,sid,j=fixture(self); before=list(s.mutations)
            if action=="stage": o[1]=object(); d.update()
            elif action=="reconnect": d.invalidate(); enroll(d,"c"*32); d.update()
            else: send(d,g,sid,action); drain(d)
            self.assertNotIn("PREPARE",s.mutations); self.assertNotIn("START",s.mutations)
            if action in {"stage","reconnect"}: self.assertEqual(s.mutations,before)
