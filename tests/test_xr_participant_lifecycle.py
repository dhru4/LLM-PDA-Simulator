import contextlib
import io
import json
from pathlib import Path
import tempfile
import threading
import shutil
import subprocess
import unittest
from unittest.mock import patch
from test_xr_participant_projection import fixture, ready, select, execute, p
from test_xr_participant_transport import gateway, hello
import test_xr_gateway_lifecycle as legacy
from test_xr_gateway_lifecycle import extension_module, Server, Subscription
from test_xr_gateway_protocol import ROOT


class ParticipantLifecycleTests(unittest.TestCase):
    def test_v2_projection_reads_only_same_owner_on_post_update(self):
        # Execute the real startup seam, overriding only local config/service/server.
        case=legacy.LifecycleTests("test_actual_extension_startup_owns_only_post_update_subscription")
        original=case.config
        def config(): return dict(original(),protocol_version=2)
        with patch.object(case,"config",side_effect=config),patch.object(legacy,"fixture",side_effect=fixture):
            case.test_actual_extension_startup_owns_only_post_update_subscription()
        module=extension_module(); host,service,owner,*_=fixture()
        subscription=Subscription()
        gateway_owner=module.GatewayOwner(config(),lambda:tuple(owner),lambda _:subscription,server_factory=Server)
        try:
            before=len(service.read_threads); gateway_owner.update()
            self.assertGreater(len(service.read_threads),before)
            self.assertIs(gateway_owner.host.service,service)
            self.assertEqual(set(service.read_threads),{threading.get_ident()})
        finally: gateway_owner.shutdown()
        self.assertEqual(subscription.count,1); self.assertFalse(service.closed)

    def test_local_completion_reset_abort_reconnect_and_stage_loss_freshness(self):
        d,s,owner,c,g,sid=gateway(); execute(d.host,"START"); d.update()
        before=d.host.revision; s.trial="COMPLETE"; s.active=False; d.update()
        self.assertGreater(d.host.revision,before); self.assertTrue(d.sessions.valid(g))
        self.assertTrue(d.host.participant_status(True,p.COMMANDS)["completed"])
        s.reset(); d.update(); self.assertFalse(d.sessions.valid(g))
        self.assertIsNone(d.host.selected)
        g2=d.receive(hello("c"*32),upgraded_at=c()); d.take_reply(g2)
        self.assertNotEqual(g,g2); self.assertFalse(d.host.participant_status(True,p.COMMANDS)["startAllowed"])
        select(d.host); s.prepare_locally(); d.update(); execute(d.host,"ABORT"); d.update()
        self.assertTrue(d.host.participant_status(True,p.COMMANDS)["aborted"])
        owner[1]=object(); d.update(); self.assertFalse(d.sessions.valid(g2))
        self.assertFalse(d.host.participant_status(True,p.COMMANDS)["scenarioLoaded"])
        self.assertEqual(s.mutations,["select","START","RESET","select","ABORT"])

    def test_participant_helper_chooses_v2_and_legacy_defaults_stay_v1(self):
        from tools import launch_xr_participant
        module=extension_module()
        config=legacy.LifecycleTests().config()
        with tempfile.TemporaryDirectory(prefix="participant-config-") as directory:
            path=Path(directory)/"config.json"; cert=Path(directory)/"cert.pem"; cert.write_text("synthetic")
            config.update(certificate=str(cert),private_key=str(cert))
            with patch.object(launch_xr_participant.gateway,"main",return_value=0) as launch:
                for version in (None,1,True,3,2):
                    config.pop("protocol_version",None)
                    if version is not None: config["protocol_version"]=version
                    path.write_text(json.dumps(config)); args=["--private-config",str(path),"--dry-run"]
                    with contextlib.redirect_stderr(io.StringIO()): result=launch_xr_participant.main(args)
                    self.assertEqual(result,0 if version==2 else 2)
                    if type(version) is int and version in (1,2): self.assertEqual(module.load_config(path)["protocol_version"],version)
                    elif version is None: self.assertNotIn("protocol_version",module.load_config(path))
                    else:
                        with self.assertRaises(p.ProtocolError): module.load_config(path)
                launch.assert_called_once_with(args)
        # Exercise generated config instead of checking PowerShell source spelling.
        with tempfile.TemporaryDirectory(prefix="participant-credentials-") as directory:
            for version in (1,2):
                private=Path(directory)/str(version)
                args=[shutil.which("pwsh") or "pwsh","-NoProfile","-File",str(ROOT/"tools/create_xr_gateway_credentials.ps1"),"-PrivateDirectory",str(private)]
                generated=subprocess.run(args+([] if version==1 else ["-ProtocolVersion","2"]),capture_output=True,text=True)
                self.assertEqual(generated.returncode,0,"Credential helper failed")
                generated_config=json.loads((private/"gateway.json").read_text())
                self.assertEqual(generated_config.get("protocol_version",1),version)
                self.assertEqual(module.load_config(private/"gateway.json").get("protocol_version",1),version)
                cleaned=subprocess.run(args+["-Cleanup"],capture_output=True,text=True)
                self.assertEqual(cleaned.returncode,0,"Credential cleanup failed")
                self.assertFalse(private.exists())
