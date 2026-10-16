"""Participant-only fixtures using the repository's actual runtime enum/status."""
import copy
import json
import dataclasses
import hashlib
import unittest
from test_xr_gateway_host import Service as LegacyService, RuntimeState, RuntimeStatus, Host, Bundle
from test_xr_gateway_protocol import p, wire as legacy_wire
from llmpda_xr_gateway import participant
from _bootstrap import import_pure

FrozenWarning=import_pure("warning_preparation").FrozenWarning

CONTEXT = dict(participant_id="synthetic", session_id="session", trial_number=1, condition_id="none")


def wire(kind="status", payload=None, **kwargs):
    value = json.loads(legacy_wire(kind, payload, **kwargs)); value["version"] = 2
    return json.dumps(value)


def bundle(**changes):
    value = dict(id="demo", label="Approved demo", description="Approved description",
                 scenario={"scenario_name":"internal"}, condition={"condition_id":"none", "label":"Private condition"},
                 runtime_mode="VALIDATION", warning_execution_mode="PREPARED",
                 context=copy.deepcopy(CONTEXT), warning_acknowledged=True)
    value.update(changes)
    return Bundle.from_local(value)


def artifact(sources):
    inputs=json.dumps(sources,sort_keys=True,separators=(",",":")).encode()
    plan=b'{}'
    return FrozenWarning(plan,inputs,hashlib.sha256(plan).hexdigest(),hashlib.sha256(inputs).hexdigest(),"synthetic",1,None)


class Service(LegacyService):
    def __init__(self):
        super().__init__(); self.trial="IDLE"; self.active=False; self.context=copy.deepcopy(CONTEXT)
        self.backend=self.scene="ready"; self.read_threads=[]
    @property
    def active_scenario(self): return copy.deepcopy(self.sources["scenario"])
    def trial_status(self):
        import threading
        self.read_threads.append(threading.get_ident())
        identity=dict(self.context)
        if self.sources["condition"] is not None:
            identity["condition_id"]=self.sources["condition"]["condition_id"]
            identity["condition_label"]=self.sources["condition"].get("label")
        return dict(identity, state=self.trial, logger={"active":self.active,"path":"C:/private/research.csv"},
                    hmi={"private":"must never be copied"})
    def observe_readiness(self):
        return {"backend":{"status":self.backend},"scene":{"status":self.scene},"devices":{"status":"unavailable"}}
    def prepare_trial(self,*args,**kwargs):
        result=super().prepare_trial(*args,**kwargs); self.trial="READY"; self.active=False
        return result
    def prepare_locally(self):
        self.prepared="PREPARED"; self.generation+=1; self.artifact=artifact(self.sources)
    def start(self,context):
        result=super().start(context); self.trial="AUTOMATED_DRIVING"; self.active=True
        return result
    def reset(self):
        result=super().reset(); self.trial="READY"; self.active=False
        return result
    def abort(self):
        result=super().abort(); self.trial="ABORTED"; self.active=False
        return result


def fixture(*, bundles=None):
    service=Service(); owner=[service,object()]; context=copy.deepcopy(CONTEXT); permissions=set(p.COMMANDS)
    host=Host(lambda:tuple(owner),protocol_version=2)
    host.bind_host(service,owner[1],bundles or [bundle()],lambda _:copy.deepcopy(context),lambda:permissions)
    return host,service,owner,context,permissions


def execute(host,kind,payload=None,permissions=None):
    if payload is None: payload={"host_revision":host.revision}
    message=p.decode(wire(kind,payload),version=2)
    return host.execute(message,session_valid=True,session_permissions=p.COMMANDS if permissions is None else permissions)


def select(host,selection="demo"):
    return execute(host,"select",{"selection_id":selection,"host_revision":host.revision})


def ready():
    values=fixture(); host,service,*_=values; select(host); service.prepare_locally(); host.observe()
    return values


class ProjectionTests(unittest.TestCase):
    def test_terminal_trial_state_overrides_runtime_running(self):
        host,service,*_=ready(); self.assertIsInstance(service.status(),RuntimeStatus)
        execute(host,"START"); revision=host.revision
        service.trial="COMPLETE"; service.active=False
        self.assertFalse(host.observe()); self.assertGreater(host.revision,revision)
        view=host.participant_status(True,p.COMMANDS)
        self.assertTrue(view["completed"]); self.assertTrue(view["resetAllowed"])
        self.assertFalse(view["running"]); self.assertFalse(view["startAllowed"])
        self.assertIs(service.state,RuntimeState.RUNNING)
        with self.assertRaises(p.ProtocolError): select(host)
        execute(host,"RESET"); self.assertFalse(host.participant_status(True,p.COMMANDS)["completed"])

    def test_ready_and_action_flags_share_admission_and_permissions(self):
        for permission in ("START","RESET"):
            host,service,*_=ready(); allowed=set(p.COMMANDS)-{permission}
            view=host.participant_status(True,allowed)
            self.assertTrue(view["ready"]); self.assertFalse(view[permission.lower()+"Allowed"])
            before=list(service.mutations)
            with self.assertRaises(p.ProtocolError): execute(host,permission,permissions=allowed)
            self.assertEqual(service.mutations,before)
        host,service,*_=ready(); self.assertTrue(host.participant_status(True,p.COMMANDS)["startAllowed"])
        self.assertEqual(execute(host,"START")["outcome"],"started")
        self.assertEqual(service.mutations,["select","START"])

    def test_artifact_context_sources_and_local_changes_fail_closed(self):
        for change in ("artifact","source","identity","condition","unsupported","bool","missing","mode"):
            host,service,owner,context,_=ready()
            if change=="artifact": service.artifact=dataclasses.replace(service.artifact,inputs_bytes=b'{}')
            if change=="source": service.sources["scenario"]["changed"]=True
            if change=="identity": service.context["session_id"]="different"
            if change=="condition": context["condition_id"]="wrong"
            if change=="unsupported": context["unobservable"]=True
            if change=="bool": context["trial_number"]=True
            if change=="missing": del service.context["participant_id"]
            if change=="mode": service.runtime_mode=None
            host.observe()
            with self.subTest(change=change):
                self.assertFalse(host.participant_status(True,p.COMMANDS)["startAllowed"])
                with self.assertRaises(p.ProtocolError): execute(host,"START")
        self.assertTrue(participant.context_matches(CONTEXT,tuple(CONTEXT.get(k) for k in participant.IDENTITY_KEYS),{"condition_id":"none"}))
        # Public context stores strings unchanged and trial_number as an integer.
        identity=dict(CONTEXT,participant_id=" synthetic ",condition_label="Private condition")
        fields=tuple(identity.get(k) for k in participant.IDENTITY_KEYS)
        condition={"condition_id":"none","label":"Private condition"}
        self.assertTrue(participant.context_matches(identity,fields,condition))
        for invalid in (dict(identity,participant_id="synthetic"),dict(identity,trial_number="1"),dict(identity,condition_label="wrong")):
            self.assertFalse(participant.context_matches(invalid,fields,condition))
        # First normal local warning preparation fills initially empty identity.
        # It must revise stale work without retiring selection or reenrollment.
        from llmpda_xr_gateway.dispatcher import Dispatcher
        from llmpda_xr_gateway.session import Sessions
        from test_xr_gateway_protocol import Clock, GRANT
        host,service,*_=fixture(); service.context.update(participant_id=None,session_id=None)
        host.observe(); select(host); selected=host.selected
        clock=Clock(); sessions=Sessions(GRANT,"xr-client",p.COMMANDS,clock=clock,protocol_version=2)
        dispatch=Dispatcher(host,sessions,clock=clock)
        generation=dispatch.receive(wire("hello",dict(grant=GRANT,client_nonce="b"*32),sequence=1,session=None),upgraded_at=0)
        dispatch.take_reply(generation); sid=sessions.current.session_id
        revision=host.revision
        dispatch.receive(wire("START",{"host_revision":revision},session=sid),generation)
        service.context=copy.deepcopy(CONTEXT); service.prepare_locally(); dispatch.update()
        self.assertTrue(sessions.valid(generation)); self.assertIs(host.selected,selected)
        self.assertGreater(host.revision,revision)
        self.assertTrue(host.participant_status(True,p.COMMANDS)["startAllowed"])
        stale=p.decode(dispatch.take_reply(generation).wire,server=True,version=2)
        self.assertEqual(stale.payload["code"],"stale")
        # A later mismatch remains visible only as safe stale/current denial.
        revision=host.revision; service.context["session_id"]="different"; dispatch.update()
        self.assertTrue(sessions.valid(generation)); self.assertGreater(host.revision,revision)
        self.assertFalse(host.participant_status(True,p.COMMANDS)["startAllowed"])
        self.assertIsNone(host.participant_status(True,p.COMMANDS)["selected_id"])

    def test_live_external_and_unknown_device_health_are_not_fabricated(self):
        host,service,*_=fixture(bundles=[bundle(warning_execution_mode="LIVE_EXTERNAL")]); select(host)
        view=host.participant_status(True,p.COMMANDS)
        self.assertFalse(view["ready"]); self.assertEqual(view["reason"],"not_ready")
        with self.assertRaises(p.ProtocolError): execute(host,"START")
        host,service,*_=ready()
        self.assertTrue(host.participant_status(True,p.COMMANDS)["ready"])
        self.assertNotIn("devices",host.participant_status(True,p.COMMANDS))
        service.backend="unavailable"; host.observe()
        self.assertFalse(host.participant_status(True,p.COMMANDS)["ready"])

    def test_unknown_unavailable_and_disconnected_views_are_safe(self):
        for change in ("unknown","contradictory","stage","closed","disconnected"):
            host,service,owner,*_=ready()
            if change=="unknown": service.trial="UNKNOWN"
            if change=="contradictory": service.active=True
            if change=="stage": owner[1]=object()
            if change=="closed": service.closed=True
            host.observe(); view=host.participant_status(change!="disconnected",p.COMMANDS)
            self.assertFalse(view["ready"]); self.assertFalse(view["startAllowed"]); self.assertFalse(view["resetAllowed"])
            p.safe_status(view)
