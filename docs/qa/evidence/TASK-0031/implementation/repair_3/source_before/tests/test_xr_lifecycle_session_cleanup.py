import contextlib
import io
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
                owner=module.GatewayOwner(dict(config,protocol_version=3),lambda:(None,None),lambda _:subscription,server_factory=Server)
                factory.assert_called_once_with(); owner.update()
                self.assertIs(owner.journal,journal); owner.shutdown()
                self.assertEqual(subscription.count,1); self.assertFalse(journal.status()["writer_alive"])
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
            def make_owner(config,accessor,subscribe):
                return real_owner(config,accessor,subscribe,server_factory=Server,audit_factory=open_audit)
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
