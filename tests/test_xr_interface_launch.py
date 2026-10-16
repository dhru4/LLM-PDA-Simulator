import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
from test_xr_interface_preparation import host_fixture
from test_xr_gateway_lifecycle import extension_module
from tools import launch_xr_interface as launch
from tools import serve_xr_participant as web
from tools import fetch_xr_participant_dependencies as dependencies


def private_config(directory):
    root=Path(directory);certificate=root/'server.pem';certificate.write_text('synthetic certificate')
    host,*_=host_fixture();bundle=host.catalog[0] if isinstance(host.catalog,tuple) else next(iter(host.catalog.values()))
    local=dict(id=bundle.id,label=bundle.label,scenario=json.loads(bundle.scenario_json),condition=json.loads(bundle.condition_json),
        runtime_mode='VALIDATION',warning_execution_mode='PREPARED',context=json.loads(bundle.context_json),warning_acknowledged=True)
    control=dict(address='127.0.0.1',port=9443,authority='localhost:9443',origins=['https://localhost:8443'],certificate=str(certificate),private_key=str(certificate),
        client_id='xr-client',permissions=list(web.commands_for(4)),grant='G'*43,grant_expires_at=time.time()+899,catalog=[local],lan_approved=False,protocol_version=4)
    control_path=root/'control.json';control_path.write_text(json.dumps(control),encoding='utf-8')
    value=dict(address='127.0.0.1',port=8443,authority='localhost:8443',origin='https://localhost:8443',certificate=str(certificate),private_key=str(certificate),control_config=str(control_path),
        enrollment_proof='P'*43,development_enabled=False,media=dict(perEyeWidth=1024,perEyeHeight=1024,deviceFrameRate=60,maxStreamingBitrateKbps=50000),lan_approved=False)
    path=root/'interface.json';path.write_text(json.dumps(value),encoding='utf-8');return path,value,control_path,control


class InterfaceLaunchTests(unittest.TestCase):
    def test_task7_explicit_v4_validation_catalog_and_no_context_defaults(self):
        with tempfile.TemporaryDirectory(prefix='interface-config-') as directory:
            path,value,control_path,control=private_config(directory);self.assertEqual(web.load_config(path)[1]['protocol_version'],4)
            for change in ('version','mode','context','warning','ack'):
                bad=copy.deepcopy(control)
                if change=='version':bad['protocol_version']=3
                if change=='mode':bad['catalog'][0]['runtime_mode']='PARTICIPANT'
                if change=='context':bad['catalog'][0]['context']={}
                if change=='warning':bad['catalog'][0]['warning_execution_mode']='LIVE_EXTERNAL'
                if change=='ack':bad['catalog'][0]['warning_acknowledged']='yes'
                control_path.write_text(json.dumps(bad),encoding='utf-8')
                with self.subTest(change=change),self.assertRaises(Exception):web.load_config(path)
    def test_old_launchers_load_config_and_clients_keep_exact_defaults(self):
        module=extension_module()
        with tempfile.TemporaryDirectory(prefix='interface-legacy-') as directory:
            _,_,path,control=private_config(directory)
            for version in (1,2,3,4):
                control['protocol_version']=version;path.write_text(json.dumps(control),encoding='utf-8')
                if version<3:self.assertEqual(module.load_config(path)['protocol_version'],version)
                else:
                    with self.assertRaises(Exception):module.load_config(path)
                    self.assertEqual(module.load_config(path,expected_version=version)['protocol_version'],version)
                for wrong in (True,None,1,2):
                    if version>=3:
                        with self.assertRaises(Exception):module.load_config(path,expected_version=wrong)
            from tools import launch_xr_participant,launch_xr_lifecycle
            self.assertTrue(callable(launch_xr_participant.main));self.assertTrue(callable(launch_xr_lifecycle.main))
    def test_task7_child_environment_excludes_meta_and_legacy_gateway(self):
        parent=dict(XR_RUNTIME_JSON='private',LLMPDA_XR_GATEWAY_CONFIG='old',LLMPDA_XR_CONTROL_VERSION='3',LLMPDA_META_TEST='old',KEEP='same')
        result=launch.build_child_environment('external.json',parent);self.assertEqual(result['KEEP'],'same');self.assertIn('XR_RUNTIME_JSON',parent)
        self.assertTrue(all(key not in result for key in parent if key!='KEEP'));self.assertTrue(Path(result['LLMPDA_XR_INTERFACE_CONFIG']).is_absolute())
        with tempfile.TemporaryDirectory(prefix='interface-launch-') as directory:
            path,*_=private_config(directory)
            with patch.object(launch.base,'build_command',return_value=['kit','accepted-xr']),patch.object(launch.base,'prepare_profile') as prepare,patch.object(launch,'ParticipantServer') as server,patch.object(launch.subprocess,'Popen') as popen:
                popen.return_value.wait.return_value=0
                args=['--kit-root',directory,'--private-config',str(path)]
                with contextlib.redirect_stdout(io.StringIO()) as output:self.assertEqual(launch.main(args+['--dry-run']),0)
                self.assertNotIn('P'*43,output.getvalue());prepare.assert_not_called();popen.assert_not_called();server.assert_not_called()
                self.assertEqual(launch.main(args),0);prepare.assert_called_once();server.return_value.shutdown.assert_called_once()
                self.assertIn('llmpda.xr.participant',popen.call_args.args[0]);self.assertNotIn('LLMPDA_XR_GATEWAY_CONFIG',popen.call_args.kwargs['env'])
    def test_dependencies_fresh_hash_license_and_task2_protection(self):
        dependencies.verify();packages=dependencies.manifest();self.assertEqual(len(packages),2)
        self.assertEqual({x['archive_sha256'] for x in packages},set(dependencies.PINNED_ARCHIVES.values()))
        files={f['path'] for p in packages for f in p['files']};self.assertEqual(files,dependencies.FILES)
        self.assertGreater((dependencies.CLIENT/'vendor/CLOUDXR-LICENSE').stat().st_size,1000)
        self.assertIn('MIT License',(dependencies.CLIENT/'vendor/IWER-LICENSE').read_text(encoding='utf-8'))
        for path in ('tools/launch_xr_interface.py','tools/fetch_xr_participant_dependencies.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py'):
            source=(dependencies.ROOT/path).read_text(encoding='utf-8');self.assertNotIn('llmpda.xr.streaming',source);self.assertNotIn('meta_webxr',source)
