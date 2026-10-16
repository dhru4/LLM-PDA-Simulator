import contextlib
import io
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch
from test_xr_lifecycle_receipts import fixture, send, drain, receipt, records, enroll, wait, p, audit, ROOT
from test_xr_command_audit import FsyncControl
from _bootstrap import import_pure


class OwnershipSettings:
    """Isolated public-ISettings-shaped store; never touches native settings."""
    def __init__(self):
        self.value = None
        self.fail = None
        self.calls = []

    def operation(self, name, key):
        assert key == audit.XR_AUDIT_OWNERSHIP_KEY
        self.calls.append(name)
        if self.fail == name:
            raise OSError("synthetic settings failure")

    def get(self, key):
        self.operation("get", key)
        return self.value

    def set_default_string(self, key, value):
        self.operation("default", key)
        if self.value is None: self.value = value

    def set_string(self, key, value):
        self.operation("set", key)
        self.value = value

    def destroy_item(self, key):
        self.operation("destroy", key)
        self.value = None


class LifecycleCleanupTests(unittest.TestCase):
    def test_closing_receipt_and_outcome_drain_before_rotation(self):
        control=FsyncControl(block=3)
        d,s,o,c,g,sid,j=fixture(self,fsync=control); self.addCleanup(control.release.set)
        send(d,g,sid,"RESET")
        wait(lambda:(d.update() or control.entered.is_set()))
        self.assertEqual(s.mutations,["select","RESET"])
        self.assertIsNone(d.take_reply(g)); self.assertTrue(d.sessions.valid(g))
        control.release.set(); drain(d); result,close=receipt(d,g)
        self.assertTrue(close); self.assertTrue(result["accepted"])
        self.assertEqual(records(j)[-1]["phase"],"outcome")
        d.invalidate(); self.assertFalse(d.sessions.valid(g))

    def test_reconnect_never_replays_unknown_or_completed_mutation(self):
        d,s,o,c,g,sid,j=fixture(self); send(d,g,sid); drain(d)
        d.invalidate()  # receipt lost after real execution
        g2,sid2=enroll(d,"c"*32)
        self.assertNotEqual(sid,sid2); d.update(); self.assertEqual(s.mutations,["select","START"])
        send(d,g2,sid,sequence=2); drain(d)
        self.assertEqual(s.mutations,["select","START"])
        self.assertEqual(records(j)[-1]["xr_session_id"],sid2)
        self.assertEqual(records(j)[-1]["reason"],"unauthorized")

    def test_fatal_audit_latch_and_shutdown_drain_are_bounded(self):
        d,s,o,c,g,sid,j=fixture(self); send(d,g,sid)
        before=time.monotonic(); self.assertEqual(d.shutdown_audit(.5),"clean")
        self.assertLess(time.monotonic()-before,.6); self.assertEqual(s.mutations,["select"])
        self.assertFalse(j.status()["writer_alive"])
        self.assertEqual(records(j)[-1]["reason"],"cancelled")
        control=FsyncControl(fail=2)
        d,s,o,c,g,sid,j=fixture(self,fsync=control); send(d,g,sid); drain(d)
        result,close=receipt(d,g); self.assertFalse(result["accepted"]); self.assertTrue(close)
        d.invalidate(); g2,sid2=enroll(d,"c"*32)
        with self.assertRaises(p.ProtocolError): send(d,g2,sid2)
        d.host.stage=object(); d.update(); self.assertTrue(d.lifecycle.failed)
        self.assertEqual(s.mutations,["select"]); self.assertEqual(d.shutdown_audit(.1),"failed")
        from test_xr_gateway_lifecycle import extension_module, Server, Subscription, LifecycleTests
        config=dict(LifecycleTests().config(),protocol_version=3)
        # Every irreversible failure uses its own store. A second constructor,
        # even from a fresh gateway module or legacy profile, creates nothing.
        for failure in ("header", "dispatcher", "factory", "subscription", "ticket"):
            settings=OwnershipSettings(); store=audit.XrAuditOwnership.for_tests(settings)
            module=extension_module(); journals=[]
            with tempfile.TemporaryDirectory() as directory:
                def factory():
                    if failure=="factory": raise OSError("synthetic constructor failure")
                    journal=audit.CommandAudit.for_tests(directory,fsync=FsyncControl(fail=1) if failure=="header" else os.fsync)
                    journals.append(journal); self.addCleanup(journal.close)
                    wait(lambda:journal.status()["ready"] or journal.status()["failed"])
                    if failure=="ticket":
                        from test_xr_command_audit import record
                        journal.submit(record(journal))
                    return journal
                class BrokenSubscription:
                    def unsubscribe(self): raise OSError("synthetic unsubscribe failure")
                class Collision(Server):
                    def start(self): raise OSError("synthetic bind collision")
                if failure=="dispatcher":
                    with patch.object(module,"Dispatcher",side_effect=RuntimeError("synthetic dispatcher construction")):
                        with self.assertRaises(p.ProtocolError):
                            module.GatewayOwner(config,lambda:(None,None),lambda _:Subscription(),
                                                ownership_store=store,server_factory=Server,audit_factory=factory)
                    self.assertFalse(store.status().busy)
                    self.assertFalse(journals[0].status()["writer_alive"])
                    continue
                if failure in {"subscription","ticket"}:
                    owner=module.GatewayOwner(config,lambda:(None,None),lambda _:BrokenSubscription() if failure=="subscription" else Subscription(),
                                              ownership_store=store,server_factory=Server,audit_factory=factory)
                    with self.assertRaises(p.ProtocolError): owner.shutdown()
                else:
                    with self.assertRaises(p.ProtocolError):
                        module.GatewayOwner(config,lambda:(None,None),lambda _:Subscription(),
                                            ownership_store=store,server_factory=Collision,audit_factory=factory)
                    owner=store.status().owner
                self.assertIsNotNone(owner); self.assertTrue(owner.closed)
                self.assertEqual(store.status().disposition,"quarantined")
                claim=store.status().claim; marker=settings.value
                with self.assertRaises(p.ProtocolError): owner.shutdown()
                self.assertEqual(store.status().claim,claim); self.assertEqual(settings.value,marker)
                fresh=extension_module()
                for version in (1,2,3):
                    with patch.object(fresh,"WssServer") as server, patch.object(audit.CommandAudit,"for_tests") as writer:
                        with self.assertRaises(p.ProtocolError):
                            fresh.GatewayOwner(dict(config,protocol_version=version),lambda:(None,None),lambda _:self.fail("subscription replaced"),
                                               ownership_store=store,server_factory=server,audit_factory=writer)
                        server.assert_not_called(); writer.assert_not_called()
                # Startup's current module consults the shared public seam
                # before even asking Kit for its post-update stream.
                with patch.object(fresh,"xr_audit_owner_store",return_value=store), \
                     patch.dict(os.environ,{"LLMPDA_XR_GATEWAY_CONFIG":"unused"}):
                    ext=fresh.GatewayExtension(); ext.on_startup("fresh")
                    self.assertEqual(ext.failure_code,"busy"); self.assertIsNone(ext.owner)
                self.assertTrue(all(not j.status()["writer_alive"] for j in journals))

        # Exact owner/token, owner context, malformed/orphaned and every public
        # store failure are fail-closed; no wrong claimant can delete a marker.
        settings=OwnershipSettings(); store=audit.XrAuditOwnership.for_tests(settings)
        owner=object(); claim=store.claim(owner); original=settings.value
        self.assertFalse(store.complete(object(),claim,clean=True))
        self.assertFalse(store.complete(owner,"f"*32,clean=True)); self.assertEqual(settings.value,original)
        errors=[]
        def other_context():
            try: store.complete(owner,claim,clean=True)
            except audit.AuditUnavailable: errors.append("blocked")
        thread=threading.Thread(target=other_context); thread.start(); thread.join(1)
        self.assertEqual(errors,["blocked"]); self.assertEqual(settings.value,original)
        self.assertTrue(store.complete(owner,claim,clean=True)); self.assertIsNone(settings.value)
        for bad in (False,{},"", "x"*129,"xr-audit-v1:"+"a"*32+":active\n", "\ud800",original):
            settings=OwnershipSettings(); settings.value=bad
            store=audit.XrAuditOwnership.for_tests(settings)
            self.assertTrue(store.status().busy)
            with self.assertRaises(audit.AuditBusy): store.claim(object())
            self.assertNotIn("default",settings.calls); self.assertEqual(settings.value,bad)
        for failed_operation in ("get","default","set","destroy"):
            settings=OwnershipSettings(); store=audit.XrAuditOwnership.for_tests(settings); owner=object()
            if failed_operation in {"set","destroy"}:
                token=store.claim(owner); settings.fail=failed_operation
                self.assertFalse(store.complete(owner,token,clean=failed_operation=="destroy"))
                self.assertTrue(store.status().busy); self.assertIsNotNone(settings.value)
                settings.fail=None
                self.assertFalse(store.complete(owner,token,clean=True))
            else:
                settings.fail=failed_operation
                with self.assertRaises((audit.AuditBusy,audit.AuditUnavailable)): store.claim(owner)
                self.assertTrue(store.status().busy)
        # A changed readback cannot be adopted or released by the old owner.
        settings=OwnershipSettings(); store=audit.XrAuditOwnership.for_tests(settings)
        owner=object(); token=store.claim(owner); settings.value="xr-audit-v1:"+"f"*32+":active"
        self.assertFalse(store.complete(owner,token,clean=True)); self.assertTrue(settings.value.endswith(":active"))
        class UnconfirmedClaim(OwnershipSettings):
            def set_default_string(self,key,value):
                self.operation("default",key)
                self.value="xr-audit-v1:"+"f"*32+":active"
        settings=UnconfirmedClaim(); store=audit.XrAuditOwnership.for_tests(settings)
        with self.assertRaises(audit.AuditUnavailable): store.claim(object())
        self.assertTrue(store.status().busy); self.assertNotIn("destroy",settings.calls)
        class UnconfirmedDelete(OwnershipSettings):
            def destroy_item(self,key):
                super().destroy_item(key)
                self.fail="get"
        settings=UnconfirmedDelete(); store=audit.XrAuditOwnership.for_tests(settings)
        owner=object(); token=store.claim(owner)
        self.assertFalse(store.complete(owner,token,clean=True))
        self.assertTrue(settings.value.endswith(":quarantined"))
        settings.fail=None
        self.assertFalse(store.complete(owner,token,clean=True))

        # Execute core code in isolated module instances against the same
        # external store: same-module reload retains identity; eviction refuses
        # the orphan marker. No production singleton is patched or cleared.
        settings=OwnershipSettings(); carb=ModuleType("carb"); native=ModuleType("carb.settings")
        carb.settings=native; native.get_settings=lambda:settings
        path=Path(audit.__file__); name="llm_pda_simulator._ownership_test"
        spec=importlib.util.spec_from_file_location(name,path)
        first=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,{name:first,"carb":carb,"carb.settings":native}):
            spec.loader.exec_module(first); store=first.xr_audit_owner_store()
            owner=object(); token=store.claim(owner); store.quarantine(owner,token)
            spec.loader.exec_module(first)
            self.assertIs(first.xr_audit_owner_store(),store)
            self.assertIs(first.xr_audit_owner_status().owner,owner)
            second=importlib.util.module_from_spec(spec)
            with patch.dict(sys.modules,{name:second}): spec.loader.exec_module(second)
            self.assertEqual(second.xr_audit_owner_status().disposition,"orphaned")
            with self.assertRaises(second.AuditBusy): second.xr_audit_owner_store().claim(object())
            self.assertEqual(settings.value,store.status().marker)

    def test_static_public_logging_factory_needs_no_second_service_or_desktop_writer(self):
        service=import_pure("study_service").StudyService
        logger=import_pure("experiment_logger").ExperimentLogger
        sentinel=object()
        with patch.object(logger,"open_xr_command_audit",return_value=sentinel) as factory:
            self.assertIs(service.open_xr_command_audit(),sentinel); factory.assert_called_once_with()
        with patch.object(audit,"open_command_audit",return_value=sentinel) as factory:
            self.assertIs(logger.open_xr_command_audit(),sentinel); factory.assert_called_once_with("0.8.0")
        from test_xr_gateway_lifecycle import extension_module, Server, Subscription
        import test_xr_gateway_lifecycle as legacy
        module=extension_module(); config=legacy.LifecycleTests().config()
        with patch.object(service,"open_xr_command_audit") as factory:
            for version in (1,2):
                owner=module.GatewayOwner(dict(config,protocol_version=version),lambda:(None,None),lambda _:Subscription(),server_factory=Server)
                owner.shutdown()
            factory.assert_not_called()
        with tempfile.TemporaryDirectory() as directory:
            journal=audit.CommandAudit.for_tests(directory); self.addCleanup(journal.close)
            wait(lambda:journal.status()["ready"]); subscription=Subscription()
            with patch.object(service,"open_xr_command_audit",return_value=journal) as factory:
                owner=module.GatewayOwner(dict(config,protocol_version=3),lambda:(None,None),lambda _:subscription,server_factory=Server,
                                          ownership_store=audit.XrAuditOwnership.for_tests(OwnershipSettings()))
                factory.assert_called_once_with(); owner.update()
                self.assertIs(owner.journal,journal); owner.shutdown()
                self.assertEqual(subscription.count,1); self.assertFalse(journal.status()["writer_alive"])
        # V3 always requires the native store, even when an audit/server factory
        # is injected. Only truly SDK-absent cold legacy operation is compatible.
        with patch.dict(sys.modules,{"carb":None,"carb.settings":None}):
            cold=audit.XrAuditOwnership()
            self.assertTrue(cold.status().sdk_absent)
            with patch.object(service,"open_xr_command_audit") as writer:
                with self.assertRaises(p.ProtocolError):
                    module.GatewayOwner(dict(config,protocol_version=3),lambda:(None,None),lambda _:self.fail("subscription"),
                                        server_factory=lambda *a,**k:self.fail("server"))
                writer.assert_not_called()
                for version in (1,2):
                    owner=module.GatewayOwner(dict(config,protocol_version=version),lambda:(None,None),lambda _:Subscription(),
                                              ownership_store=cold,server_factory=Server)
                    owner.shutdown()
                writer.assert_not_called()
        carb=ModuleType("carb"); native=ModuleType("carb.settings"); carb.settings=native
        native.get_settings=lambda:None
        with patch.dict(sys.modules,{"carb":carb,"carb.settings":native}):
            unavailable=audit.XrAuditOwnership()
            self.assertTrue(unavailable.status().busy); self.assertFalse(unavailable.status().sdk_absent)
            for version in (1,2,3):
                with self.assertRaises(p.ProtocolError):
                    module.GatewayOwner(dict(config,protocol_version=version),lambda:(None,None),lambda _:self.fail("subscription"),
                                        ownership_store=unavailable,server_factory=lambda *a,**k:self.fail("server"),
                                        audit_factory=lambda:self.fail("journal"))
        with patch.dict(sys.modules,{"carb":None,"carb.settings":None}):
            self.assertTrue(unavailable.status().busy); self.assertFalse(unavailable.status().sdk_absent)
        def acquisition_error(): raise RuntimeError("synthetic acquisition error")
        native.get_settings=acquisition_error
        with patch.dict(sys.modules,{"carb":carb,"carb.settings":native}):
            unavailable=audit.XrAuditOwnership()
            self.assertTrue(unavailable.status().busy); self.assertFalse(unavailable.status().sdk_absent)
        settings=OwnershipSettings(); store=audit.XrAuditOwnership.for_tests(settings)
        with tempfile.TemporaryDirectory() as directory:
            claims=[]
            for _ in range(3):
                fresh=extension_module(); subscription=Subscription()
                def factory():
                    self.assertTrue(store.status().busy)
                    self.assertEqual(store.status().disposition,"active")
                    journal=audit.CommandAudit.for_tests(directory); self.addCleanup(journal.close)
                    wait(lambda:journal.status()["ready"]); return journal
                owner=fresh.GatewayOwner(dict(config,protocol_version=3),lambda:(None,None),lambda _:subscription,
                                         ownership_store=store,server_factory=Server,audit_factory=factory)
                claims.append(store.status().claim)
                self.assertIs(store.status().owner,owner)
                owner.shutdown(); owner.shutdown()
                self.assertEqual(subscription.count,1); self.assertFalse(store.status().busy)
                self.assertIsNone(settings.value); self.assertEqual(Server.active,0)
            self.assertEqual(len(set(claims)),3)
        from tools import launch_xr_lifecycle
        with tempfile.TemporaryDirectory() as directory,patch.object(launch_xr_lifecycle.gateway,"main",return_value=0) as launch:
            path=Path(directory)/"config.json"
            for version in (1,2,True,3):
                path.write_text(json.dumps({"protocol_version":version}))
                with contextlib.redirect_stderr(io.StringIO()): result=launch_xr_lifecycle.main(["--private-config",str(path),"--dry-run"])
                self.assertEqual(result,0 if version==3 else 2)
            launch.assert_called_once()
        marker="LLMPDA_XR_CONTROL_VERSION"
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"config.json"; path.write_text(json.dumps({"protocol_version":3}))
            for previous in (None,"previous"):
                for fails in (False,True):
                    with patch.dict(os.environ,{},clear=False):
                        if previous is None: os.environ.pop(marker,None)
                        else: os.environ[marker]=previous
                        def delegate(args):
                            self.assertEqual(os.environ[marker],"3")
                            if fails: raise RuntimeError("synthetic delegation failure")
                            return 0
                        with patch.object(launch_xr_lifecycle.gateway,"main",side_effect=delegate):
                            if fails:
                                with self.assertRaises(RuntimeError): launch_xr_lifecycle.main(["--private-config",str(path),"--dry-run"])
                            else: self.assertEqual(launch_xr_lifecycle.main(["--private-config",str(path),"--dry-run"]),0)
                        self.assertEqual(os.environ.get(marker),previous)
                        if previous is None: self.assertNotIn(marker,os.environ)
        # Execute the actual startup branch with local composition only. Default
        # remains exactly the accepted one-positional injectable loader call.
        omni=ModuleType("omni"); kit=ModuleType("omni.kit"); app=ModuleType("omni.kit.app")
        omni.kit=kit; kit.app=app
        app.get_app=lambda:SimpleNamespace(get_post_update_event_stream=lambda:SimpleNamespace(create_subscription_to_pop=lambda callback,**kwargs:Subscription()))
        simulator=ModuleType("llm_pda_simulator.extension"); simulator.get_existing_study_service=lambda:(None,None)
        real_owner=module.GatewayOwner
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"config.json"; cert=Path(directory)/"cert.pem"; cert.write_text("synthetic")
            base=legacy.LifecycleTests().config(); base.update(certificate=str(cert),private_key=str(cert))
            journals=[]
            def open_audit():
                journal=audit.CommandAudit.for_tests(Path(directory)/"journals")
                journals.append(journal); self.addCleanup(journal.close)
                return journal
            store=audit.XrAuditOwnership.for_tests(OwnershipSettings())
            def make_owner(config,accessor,subscribe):
                return real_owner(config,accessor,subscribe,server_factory=Server,audit_factory=open_audit,ownership_store=store)
            cases=[(None,1,True),(None,2,True),(None,3,False),("3",3,True),("3",1,False),("3",2,False),("2",2,False),("",3,False)]
            for value,version,accepted in cases:
                path.write_text(json.dumps(dict(base,protocol_version=version)))
                with patch.dict(sys.modules,{"omni":omni,"omni.kit":kit,"omni.kit.app":app,"llm_pda_simulator.extension":simulator}), \
                     patch.dict(os.environ,{"LLMPDA_XR_GATEWAY_CONFIG":str(path)},clear=False), \
                     patch.object(module,"GatewayOwner",side_effect=make_owner), \
                     patch.object(module,"load_config",wraps=module.load_config) as loader:
                    if value is None: os.environ.pop(marker,None)
                    else: os.environ[marker]=value
                    extension=module.GatewayExtension(); extension.on_startup("gateway")
                    self.assertEqual(extension.owner is not None,accepted)
                    if value is None: loader.assert_called_once_with(str(path))
                    elif value=="3": loader.assert_called_once_with(str(path),expected_version=3)
                    else: loader.assert_not_called()
                    extension.on_shutdown(); self.assertIsNone(module._active)
            self.assertEqual(len(journals),1); self.assertFalse(journals[0].status()["writer_alive"])
