import copy
import json
from types import SimpleNamespace
import unittest
from test_xr_gateway_protocol import ROOT, p, wire
from llmpda_xr_gateway.host import Host, Bundle
from _bootstrap import import_pure


runtime = import_pure("platform_runtime")
RuntimeState = runtime.RuntimeState
RuntimeStatus = runtime.RuntimeStatus
RuntimeMode = runtime.RuntimeMode


class Artifact:
    inputs_digest = "i"; plan_digest = "p"
    def input_copy(self): return {"scenario":{},"condition":{}}
    def plan_copy(self): return {}


class Service:
    def __init__(self):
        self.state=RuntimeState.EMPTY; self.epoch=0; self.event_sequence=0; self.closed=False
        self.is_applied=False; self.warning_execution_mode="PREPARED"; self.runtime_mode=None
        self.prepared="NOT_PREPARED"; self.generation=0; self.artifact=None
        self.sources={"scenario":None,"condition":None,"provider_policy_digest":None}
        self.mutations=[]; self.fail=False
    def status(self):
        return RuntimeStatus(state=self.state,epoch=self.epoch,event_sequence=self.event_sequence,
                             closed=self.closed,plan_digest=None,runtime_mode=self.runtime_mode,
                             manager_attached=True)
    def preparation_status(self): return {"status":self.prepared,"generation":self.generation}
    def prepared_warning(self): return self.artifact
    def warning_preparation_sources(self): return copy.deepcopy(self.sources)
    def prepare_trial(self,scenario,condition,*,runtime_mode,warning_execution_mode):
        self.mutations.append("select"); self.event_sequence+=1
        self.runtime_mode=RuntimeMode.parse(runtime_mode); self.warning_execution_mode=warning_execution_mode
        self.state=RuntimeState.ARMED; self.is_applied=True; self.prepared="NOT_PREPARED"; self.artifact=None
        self.sources={"scenario":scenario,"condition":condition,"provider_policy_digest":None}
        return not self.fail, [], [], None
    def start(self,context):
        if self.fail: raise RuntimeError("SECRET C:/private /World/Vehicle")
        self.mutations.append("START"); self.state=RuntimeState.RUNNING; self.event_sequence+=1
        return SimpleNamespace(state=self.state)
    def reset(self):
        self.mutations.append("RESET"); self.state=RuntimeState.ARMED; self.epoch+=1; self.event_sequence+=1
        return True
    def abort(self):
        self.mutations.append("ABORT"); self.state=RuntimeState.ABORTED; self.event_sequence+=1
        return SimpleNamespace(state=self.state)
    def shutdown(self): raise AssertionError("Gateway must not shut down owner")
    def prepare_locally(self):
        self.prepared="PREPARED"; self.generation+=1; self.artifact=Artifact()


def fixture():
    service=Service(); stage=object(); owner=[service,stage]
    bundle=Bundle.from_local(dict(id="demo",label="Approved demo",scenario={"scenario_name":"demo"},
        condition={"condition_id":"none"},runtime_mode="VALIDATION",warning_execution_mode="PREPARED",
        context={"participant_id":"synthetic"},warning_acknowledged=True))
    context={"participant_id":"synthetic"}; permissions=set(p.COMMANDS)
    host=Host(lambda:tuple(owner))
    host.bind_host(service,stage,[bundle],lambda _:copy.deepcopy(context),lambda:permissions)
    return host,service,owner,context,permissions


def command(host,kind,payload=None,sequence=2):
    if payload is None: payload={"host_revision":host.revision}
    return p.decode(wire(kind,payload,sequence=sequence))


def select(host):
    return host.execute(command(host,"select",{"selection_id":"demo","host_revision":host.revision}))


class HostTests(unittest.TestCase):
    def test_real_runtime_states_project_exact_wire_labels(self):
        host,service,*_=fixture()
        self.assertIsInstance(service.status(),RuntimeStatus)
        self.assertEqual(host.snapshot["state"],"EMPTY")
        select(host); service.prepare_locally(); host.observe()
        before=list(service.mutations)
        for state in RuntimeState:
            with self.subTest(state=state):
                service.state=state
                self.assertIsInstance(service.status().state,RuntimeState)
                host.observe()
                self.assertEqual(host.snapshot["state"],state.name)
                self.assertEqual(host.snapshot["ready"],state is RuntimeState.ARMED)
                status=host.execute(command(host,"status",{}))
                self.assertEqual(status["state"],state.name)
                self.assertEqual(service.mutations,before)
        for invalid in ("ARMED", " armed", "unknown", None, 1):
            with self.subTest(invalid=invalid):
                service.state=invalid; host.observe()
                self.assertEqual(host.snapshot["state"],"UNAVAILABLE")
                with self.assertRaises(p.ProtocolError): host.execute(command(host,"START"))
                self.assertEqual(service.mutations,before)

    def test_existing_service_only_no_parallel_manager_or_logger(self):
        host,service,owner,_,_=fixture()
        self.assertIs(host.service,service)
        with self.assertRaises(p.ProtocolError): host.bind_host(Service(),owner[1],[],lambda _: {},lambda:())
        source=(ROOT/"app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py").read_text()
        for forbidden in ("StudyService(","PlatformRuntime(","ExperimentLogger(",".run(",".shutdown("):
            self.assertNotIn(forbidden,source)
        self.assertEqual(service.mutations,[])
        owner[:]=[None,None]; host.observe()
        with self.assertRaises(p.ProtocolError): select(host)
        self.assertEqual(service.mutations,[])

    def test_selection_resolves_only_host_approved_bundles(self):
        host,service,*_=fixture()
        for selection in ("unknown","other"):
            with self.assertRaises(p.ProtocolError): host.execute(command(host,"select",{"selection_id":selection,"host_revision":host.revision}))
        self.assertEqual(service.mutations,[])
        result=select(host); self.assertEqual(result["selected_id"],"demo"); self.assertFalse(result["ready"])
        self.assertEqual(service.sources["scenario"],{"scenario_name":"demo"})
        service.state=RuntimeState.RUNNING; host.observe()
        count=len(service.mutations)
        with self.assertRaises(p.ProtocolError): select(host)
        self.assertEqual(len(service.mutations),count)

    def test_start_requires_current_preparation_mode_context_and_permissions(self):
        for change in ("preparation","mode","context","permissions","applied","artifact"):
            host,service,owner,context,permissions=fixture(); select(host)
            service.prepare_locally(); host.observe()
            if change=="preparation": service.prepared="STALE"
            if change=="mode": service.warning_execution_mode="LIVE_EXTERNAL"
            if change=="context": context["trial_number"]=2
            if change=="permissions": permissions.remove("START")
            if change=="applied": service.is_applied=False
            if change=="artifact": service.artifact=None
            host.observe(); count=len(service.mutations)
            with self.subTest(change=change),self.assertRaises(p.ProtocolError): host.execute(command(host,"START"))
            self.assertEqual(len(service.mutations),count)
        host,service,*_=fixture(); select(host); service.prepare_locally(); host.observe()
        self.assertTrue(host.snapshot["ready"])
        self.assertEqual(host.execute(command(host,"START"))["state"],"RUNNING")

    def test_host_observes_local_reset_reprepare_artifact_and_stage_changes(self):
        for change in ("reset","reprepare","stage","service","sources","context","artifact"):
            host,service,owner,context,_=fixture(); select(host); service.prepare_locally(); host.observe()
            revision=host.revision; count=len(service.mutations)
            if change=="reset": service.epoch+=1; service.event_sequence+=1
            if change=="reprepare": service.event_sequence+=1
            if change=="stage": owner[1]=object()
            if change=="service": owner[0]=Service()
            if change=="sources": service.sources["scenario"]["changed"]=True
            if change=="context": context["trial_number"]=2
            if change=="artifact": service.prepare_locally()
            rotated=host.observe()
            self.assertGreater(host.revision,revision)
            self.assertEqual(rotated,change!="artifact")
            with self.assertRaises(p.ProtocolError): host.execute(command(host,"START",{"host_revision":revision}))
            self.assertEqual(len(service.mutations),count)

    def test_authoritative_receipts_and_redacted_errors(self):
        host,service,*_=fixture(); select(host); service.prepare_locally(); host.observe()
        service.fail=True
        with self.assertRaises(p.ProtocolError) as error: host.execute(command(host,"START"))
        self.assertEqual(str(error.exception),"rejected")
        self.assertEqual(service.mutations,["select"])
        service.fail=False
        self.assertEqual(host.execute(command(host,"START"))["state"],"RUNNING")
        reset=host.execute(command(host,"RESET")); self.assertEqual(reset["epoch"],1)
        self.assertIsNone(reset["selected_id"])
        self.assertEqual(host.execute(command(host,"ABORT"))["state"],"ABORTED")
