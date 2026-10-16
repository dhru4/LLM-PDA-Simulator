import ast
import importlib.util
import contextlib
import io
import json
from pathlib import Path
import sys
import time
import tempfile
import weakref
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch
from test_xr_gateway_protocol import ROOT, GRANT
from test_xr_gateway_host import fixture


def extension_module():
    omni=ModuleType("omni"); ext=ModuleType("omni.ext"); ext.IExt=object; omni.ext=ext
    path=ROOT/"app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py"
    spec=importlib.util.spec_from_file_location("llmpda_xr_gateway._lifecycle_test",path)
    module=importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules,{"omni":omni,"omni.ext":ext}): spec.loader.exec_module(module)
    return module


class Server:
    active=0
    def __init__(self,*args,**kwargs): self.running=False
    def start(self): self.running=True; Server.active+=1
    def shutdown(self):
        if self.running: Server.active-=1
        self.running=False


class Subscription:
    def __init__(self): self.count=0
    def unsubscribe(self): self.count+=1


class LifecycleTests(unittest.TestCase):
    def config(self):
        return dict(catalog=[],permissions=["status"],grant=GRANT,client_id="xr-client",grant_expires_at=time.time()+899,
                    address="127.0.0.1",port=9443,authority="localhost:9443",origins=["https://localhost"],
                    certificate="external",private_key="external",lan_approved=False)

    def test_actual_extension_startup_owns_only_post_update_subscription(self):
        module = extension_module()
        _, service, owner, *_ = fixture()
        active_subscriptions = set()
        all_subscriptions = []
        stream_requests = []

        class OwnedSubscription:
            def __init__(self, callback):
                self.callback = callback
                self.unsubscribe_count = 0
                active_subscriptions.add(self)
                all_subscriptions.append(self)

            def unsubscribe(self):
                self.unsubscribe_count += 1
                active_subscriptions.remove(self)

        class PostStream:
            def create_subscription_to_pop(self, callback, *, name):
                self.assert_name = name
                return OwnedSubscription(callback)

        post_stream = PostStream()

        class App:
            def get_update_event_stream(self):
                raise AssertionError("Gateway mutation must not run in ordinary update")

            def get_post_update_event_stream(self):
                stream_requests.append("post")
                return post_stream

        omni = ModuleType("omni")
        kit = ModuleType("omni.kit")
        app = ModuleType("omni.kit.app")
        app.get_app = lambda: App()
        omni.kit = kit
        kit.app = app
        simulator_extension = ModuleType("llm_pda_simulator.extension")
        simulator_extension.get_existing_study_service = lambda: tuple(owner)
        real_owner = module.GatewayOwner

        def make_owner(config, accessor, subscribe):
            return real_owner(config, accessor, subscribe, server_factory=Server)

        with patch.dict(sys.modules, {"omni": omni, "omni.kit": kit, "omni.kit.app": app,
                                     "llm_pda_simulator.extension": simulator_extension}), \
             patch.dict(module.os.environ, {"LLMPDA_XR_GATEWAY_CONFIG": "synthetic-private-config"}), \
             patch.object(module, "load_config", side_effect=lambda _: self.config()), \
             patch.object(module, "GatewayOwner", side_effect=make_owner):
            for cycle in range(3):
                extension = module.GatewayExtension()
                extension.on_startup("gateway")
                self.assertIsNone(extension.failure_code)
                self.assertIsNotNone(extension.owner)
                self.assertEqual(len(active_subscriptions), 1)
                self.assertEqual(Server.active, 1)
                self.assertEqual(stream_requests, ["post"] * (cycle + 1))
                self.assertEqual(post_stream.assert_name, "llmpda.xr.gateway")
                subscription = next(iter(active_subscriptions))
                subscription.callback(None)
                self.assertIs(extension.owner.host.service, service)

                duplicate = module.GatewayExtension()
                duplicate.on_startup("duplicate")
                self.assertEqual(duplicate.failure_code, "busy")
                self.assertEqual(len(active_subscriptions), 1)
                duplicate.on_shutdown()
                extension.on_shutdown()
                extension.on_shutdown()
                self.assertEqual(subscription.unsubscribe_count, 1)
                self.assertEqual(len(active_subscriptions), 0)
                self.assertEqual(Server.active, 0)
                self.assertIsNone(module._active)
                self.assertFalse(service.closed)
            self.assertEqual(len(all_subscriptions), 3)
            self.assertEqual(service.mutations, [])

    def test_shutdown_reenable_and_partial_startup_release(self):
        module=extension_module(); host,service,owner,*_=fixture()
        for _ in range(3):
            sub=Subscription()
            gateway=module.GatewayOwner(self.config(),lambda:tuple(owner),lambda _:sub,server_factory=Server)
            self.assertEqual(Server.active,1)
            gateway.shutdown(); gateway.shutdown()
            self.assertEqual(Server.active,0); self.assertEqual(sub.count,1); self.assertEqual(gateway.sessions.grant,"")
        with self.assertRaises(Exception):
            module.GatewayOwner(self.config(),lambda:tuple(owner),lambda _:None,server_factory=Server)
        self.assertEqual(Server.active,0)
        # Publication is weak and only the current owner may clear it.
        source=(ROOT/"extension/llm_pda.simulator/llm_pda_simulator/extension.py").read_text()
        tree=ast.parse(source)
        tree.body=[node for node in tree.body if not isinstance(node,(ast.Import,ast.ImportFrom))]
        class Frame:
            def __enter__(self): return self
            def __exit__(self,*_): pass
        class Editor:
            fail=False
            def build_ui(self):
                if self.fail: raise RuntimeError("synthetic")
            def get_existing_study_service(self): return service,owner[1]
            def shutdown(self): pass
        scope=dict(weakref=weakref,omni=SimpleNamespace(ext=SimpleNamespace(IExt=object)),
                   ui=SimpleNamespace(Window=lambda *a,**k:SimpleNamespace(frame=Frame()),ScrollingFrame=Frame),
                   ScenarioEditor=Editor,ensure_data_directories=lambda:None,
                   traceback=SimpleNamespace(format_exc=lambda:"synthetic"))
        exec(compile(tree,"owner-publication","exec"),scope)
        cls=scope["LlmPdaSimulatorExtension"]; cls._get_extension_root=staticmethod(lambda _:None)
        with contextlib.redirect_stdout(io.StringIO()):
            first=cls(); first.on_startup("one")
            self.assertIs(scope["get_existing_study_service"]()[0],service)
            second=cls(); second.on_startup("two"); first.on_shutdown()
            self.assertIs(scope["get_existing_study_service"]()[0],service)
            second.on_shutdown(); self.assertEqual(scope["get_existing_study_service"](),(None,None))
            Editor.fail=True; second.on_startup("fail")
            self.assertEqual(scope["get_existing_study_service"](),(None,None))

    def test_service_owner_not_shutdown_and_desktop_remains_usable(self):
        module=extension_module(); host,service,owner,*_=fixture()
        owner[:]=[None,None]
        gateway=module.GatewayOwner(self.config(),lambda:tuple(owner),lambda _:Subscription(),server_factory=Server)
        gateway.update(); self.assertEqual(gateway.host.snapshot["state"],"UNAVAILABLE")
        owner[:]=[service,object()]; gateway.update()
        self.assertIs(gateway.host.service,service)
        gateway.shutdown(); self.assertFalse(service.closed)
        self.assertEqual(service.mutations,[])
        source=(ROOT/"extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py").read_text()
        module_ast=ast.parse(source)
        accessor=next(node for node in ast.walk(module_ast) if isinstance(node,ast.FunctionDef) and node.name=="get_existing_study_service")
        self.assertNotIn("_ensure_manager",ast.unparse(accessor))
        self.assertNotIn("shutdown",ast.unparse(accessor))
        with tempfile.TemporaryDirectory(prefix="gateway-config-test-") as directory:
            root=Path(directory); (root/"certificate.pem").write_text("synthetic")
            config=self.config(); config["certificate"]=config["private_key"]=str(root/"certificate.pem")
            config["grant_expires_at"]=2000
            path=root/"gateway.json"; path.write_text(json.dumps(config))
            self.assertEqual(module.load_config(path,now=lambda:1101)["client_id"],"xr-client")
            for now in (2000,2001,1000):
                with self.assertRaises(Exception): module.load_config(path,now=lambda:now)
            # Additive launcher retains the accepted profile preparation boundary.
            from tools import launch_xr_gateway, launch_kit1103
            with patch.object(launch_xr_gateway.base,"validate_inputs",return_value=Path(directory)/"runtime.json"), \
                 patch.object(launch_xr_gateway,"build_command",return_value=["kit","--enable","llmpda.xr.gateway"]), \
                 patch.object(launch_xr_gateway.base,"build_child_environment",return_value={}), \
                 patch.object(launch_xr_gateway.base,"launch",return_value=0) as launch, \
                 patch.object(launch_kit1103,"prepare_profile") as prepare:
                args=["--kit-root",directory,"--private-config",str(path)]
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(launch_xr_gateway.main(args+["--dry-run"]),0)
                prepare.assert_not_called(); launch.assert_not_called()
                self.assertEqual(launch_xr_gateway.main(args),0)
                prepare.assert_called_once(); launch.assert_called_once()
                self.assertEqual(launch.call_args.args[1]["LLMPDA_XR_GATEWAY_CONFIG"],str(path.resolve()))
