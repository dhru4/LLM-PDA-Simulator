import ast
import asyncio
import contextlib
import gc
import importlib.util
from pathlib import Path
import sys
from types import ModuleType,SimpleNamespace
import unittest
import weakref
from enum import IntEnum
from unittest.mock import patch
from test_xr_interface_preparation import PreparationService
from test_xr_gateway_protocol import ROOT

PARTICIPANT=ROOT/'app_exts/llmpda.xr.participant'
if str(PARTICIPANT) not in sys.path:sys.path.insert(0,str(PARTICIPANT))
from llmpda_xr_participant.media import MediaOwner,rigid
from llmpda_xr_participant import media as participant_media

GUI='/xr/profile/vr/gui/layers'


class ItemTypes(IntEnum):
    BOOL=1;INT=2;FLOAT=3;STRING=4;DICTIONARY=5;COUNT=6


def carb_adapter(values,write):
    """Installed v4 observation: generic empty containers missing; typed empty exists."""
    live=weakref.WeakSet();typed=[]
    class Item:
        def __init__(self,value):self.value=value;live.add(self)
        def __bool__(self):return bool(self.value)
    def generic(path,value):
        write(path,value)
        if type(value) in (list,dict) and not value:values.pop(path,None)
    def string_array(path,value):
        typed.append((path,list(value)));write(path,list(value) if value else {})
    settings=SimpleNamespace(get=lambda path:values.get(path),set=generic,set_string_array=string_array,
        get_settings_dictionary=lambda path:Item(values[path]) if path in values else None,
        destroy_item=lambda path:values.pop(path,None),typed_writes=typed)
    dictionary=SimpleNamespace(live=live,
        get_item_type=lambda item:{bool:ItemTypes.BOOL,int:ItemTypes.INT,float:ItemTypes.FLOAT,str:ItemTypes.STRING,list:ItemTypes.DICTIONARY,tuple:ItemTypes.DICTIONARY,dict:ItemTypes.DICTIONARY}.get(type(item.value),ItemTypes.COUNT),
        get_item_child_count=lambda item:len(item.value),
        get_array_length=lambda item:len(item.value) if type(item.value) in (list,tuple) else 0,
        is_accessible_as_array_of=lambda kind,item:type(item.value) in (list,tuple) and bool(item.value) and all(type(entry) is str for entry in item.value))
    return settings,dictionary


def approved_stage():
    layer=SimpleNamespace(anonymous=False,realPath=str(ROOT/'scenes/highway_v4_physics.usda'))
    return SimpleNamespace(GetRootLayer=lambda:layer)


def native_media_fixture():
    """Public-shaped USD/settings objects; exercises the production strict resolver."""
    identity=((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1))
    class Prim:
        def __init__(self,kind,path,parent=None):self.kind=kind;self.path=path;self.parent=parent;self.matrix=identity;self.active=True
        def IsActive(self):return self.active
        def IsDefined(self):return True
        def IsA(self,kind):return self.kind==kind
        def GetPath(self):return self.path
        def GetParent(self):return self.parent
    ego=Prim('Xform','/ego');camera=Prim('Camera','/ego/camera',ego)
    approved=approved_stage();approved.units=1.0;approved.prims={'/ego':ego,'/ego/camera':camera}
    approved.GetPrimAtPath=lambda path:approved.prims.get(path)
    contract=SimpleNamespace(root_layer='highway_v4_physics.usda',meters_per_unit=1.0,
        roles=[SimpleNamespace(role_id='ego',actor_kind='ego',path='/ego'),SimpleNamespace(role_id='ego.camera',actor_kind='camera',path='/ego/camera')])
    stage=[approved];opened=[True];values={'/xr/persistence/enabled':False};calls=[];active=[False]
    def write(key,value):calls.append(('write',key));values[key]=value
    settings,dictionary=carb_adapter(values,write)
    head=SimpleNamespace(get_pose_desc=lambda:SimpleNamespace(validity_flags=3,pose_matrix=identity))
    def enable(name):calls.append(('enable',name));active[0]=True
    def disable():calls.append(('disable',));active[0]=False
    core=SimpleNamespace(is_xr_enabled=lambda:active[0],get_profile=lambda _:SimpleNamespace(get_persistent_path=lambda:'/xr/profile/vr/'),
        request_enable_profile=enable,request_disable_profile=disable,get_input_device=lambda _:head,
        get_world_transform_matrix=lambda prim:prim.matrix,schedule_teleport_to_view=lambda *_:calls.append(('anchor',)),detach_stage_anchor=lambda:calls.append(('detach',)))
    xr=SimpleNamespace(get_setting_location=lambda token:'/xr/system/openxr/runtime' if isinstance(token,str)
        else '/xr/profile/vr/'+token[0].replace('profile/persistent/','').replace('profile/',''))
    owner=MediaOwner(core,xr,settings,None,lambda:stage[0],contract,stage_opened=lambda:opened[0],render_barrier=lambda:asyncio.sleep(0),dictionary=dictionary,item_types=ItemTypes)
    pxr=ModuleType('pxr');pxr.UsdGeom=SimpleNamespace(Xform='Xform',Camera='Camera',GetStageMetersPerUnit=lambda stage:stage.units)
    return SimpleNamespace(owner=owner,stage=stage,opened=opened,approved=approved,contract=contract,values=values,calls=calls,core=core,xr=xr,settings=settings,dictionary=dictionary,pxr=pxr,head=head)


def editor_fixture():
    tree=ast.parse((ROOT/'extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py').read_text(encoding='utf-8'))
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ScenarioEditor')
    cls.body=[n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name in {'get_existing_study_service','ensure_existing_study_service'}]
    stage=[object()];scope={'omni':SimpleNamespace(usd=SimpleNamespace(get_context=lambda:SimpleNamespace(get_stage=lambda:stage[0])))}
    exec(compile(ast.Module(body=[cls],type_ignores=[]),'actual-editor-accessors','exec'),scope)
    editor=scope['ScenarioEditor']();editor._composition_closed=False;editor.manager=None;editor.manager_stage=None;created=[]
    def create():editor.manager=PreparationService();editor.manager_stage=stage[0];created.append(editor.manager)
    editor._ensure_manager=create
    return editor,stage,created


def shutdown_fixture():
    """Load actual composition; simulate only Kit's documented instance teardown."""
    omni=ModuleType('omni');ext=ModuleType('omni.ext');ext.IExt=object;omni.ext=ext
    with patch.dict(sys.modules,{'omni':omni,'omni.ext':ext}):
        spec=importlib.util.spec_from_file_location('llmpda_xr_participant._shutdown_case',PARTICIPANT/'llmpda_xr_participant/extension.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    future=asyncio.get_running_loop().create_future();calls=[]
    class Media:
        def stop(self):calls.append('media_stop');return future
        def status(self):return dict(profile_owned=False,anchor_owned=False,stopping=True,failed=False,setting_count=0,calibrations=0)
        def diagnostics(self):return dict(phase='stopping',failure_phase=None,failure_reason=None,scene_admitted=True,cleanup_failed=False)
        def failure_details(self):return dict.fromkeys(participant_media.FAILURE_FIELDS)
    class Gateway:
        def shutdown(self):calls.append('gateway_shutdown')
    record=module._Ownership();record.media=Media();record.gateway=Gateway();module._active=record
    extension=module.ParticipantExtension();extension._owner=record;extension.media=record.media;extension.gateway=record.gateway
    return SimpleNamespace(module=module,record=record,extension=extension,future=future,calls=calls)


class CompositionTests(unittest.IsolatedAsyncioTestCase):
    async def test_empty_warning_root_retires_original_owner_after_clean_media_completion(self):
        from test_xr_warning_view import residual_fixture,make_view
        f=residual_fixture();state=shutdown_fixture();record=state.record
        record.warning=make_view(f);warning=record.warning;path=warning.namespace
        state.module._shutdown(record)
        self.assertTrue(record.stop_started);self.assertTrue(record.gateway_clean)
        self.assertFalse(record.completed);self.assertFalse(record.quarantined)
        self.assertIs(state.module._active,record);self.assertFalse(warning.cleanup_complete)
        self.assertIsNotNone(state.module.get_media_status());self.assertIsNotNone(state.module.get_media_diagnostics())
        self.assertEqual(f.removals,[]);state.extension.__dict__.clear()
        # Future completion represents the unchanged media inactive/render barrier.
        state.future.set_result(True);await asyncio.sleep(0)
        self.assertTrue(record.completed);self.assertFalse(record.quarantined)
        self.assertTrue(warning.cleanup_complete);self.assertFalse(warning.failed)
        self.assertEqual(f.removals,[('usd',path),('fabric',path)])
        self.assertEqual(f.usd,{});self.assertEqual(f.rt,{})
        self.assertIsNone(state.module._active);self.assertIsNone(state.module.get_media_status())
        self.assertIsNone(state.module.get_media_diagnostics());self.assertIsNone(state.module.get_warning_view_status())
        self.assertEqual(state.calls,['gateway_shutdown','media_stop'])

    async def test_warning_root_cleanup_failure_keeps_original_owner_quarantined(self):
        from test_xr_warning_view import residual_fixture,make_view,warning_view
        for defect in ('dirty_root','failed_delete','wrong_stage','failed_media'):
            with self.subTest(defect=defect):
                f=residual_fixture();state=shutdown_fixture();record=state.record
                record.warning=make_view(f);warning=record.warning;path=warning.namespace
                self.addCleanup(warning_view._claims.pop,path,None)
                state.module._shutdown(record)
                if defect=='dirty_root':f.rt[path].attributes.append('remaining_resource')
                elif defect=='failed_delete':f.remove_fault='fabric_false'
                elif defect=='wrong_stage':f.current_stage[0]=object()
                state.extension.__dict__.clear();state.future.set_result(defect!='failed_media')
                await asyncio.sleep(0)
                self.assertTrue(record.completed);self.assertTrue(record.quarantined)
                self.assertEqual(record.failure_code,'unavailable');self.assertIs(state.module._active,record)
                self.assertIsNotNone(state.module.get_media_status());self.assertIsNotNone(state.module.get_media_diagnostics())
                if defect!='failed_media':
                    self.assertTrue(warning.failed);self.assertFalse(warning.cleanup_complete)
                    self.assertIs(warning_view._claims[path],warning)
                self.assertEqual(state.calls,['gateway_shutdown','media_stop'])

    async def test_warning_view_uses_existing_owner_service_and_post_update(self):
        from test_xr_warning_view import view_fixture,make_view
        f=view_fixture();state=shutdown_fixture();module=state.module;record=state.record
        calls=[];record.media=SimpleNamespace(status=lambda:dict(profile_owned=True,stopping=False,failed=False),
            core=SimpleNamespace(is_xr_enabled=lambda:True),stage=f.stage,stage_getter=lambda:f.stage,
            contract=SimpleNamespace(meters_per_unit=1,roles=[SimpleNamespace(role_id='ego.camera',actor_kind='camera',path='/camera')]),
            update=lambda:calls.append('media'),stop=lambda:(calls.append('stop'),state.future)[1])
        def accessor():calls.append('borrow');return f.service,f.stage
        def update(record):module._update_warning(record,accessor=accessor,window_getter=lambda:f.window,factory=lambda *args:make_view(f))
        tree=ast.parse((PARTICIPANT/'llmpda_xr_participant/extension.py').read_text())
        subscribe=next(node for node in ast.walk(tree) if isinstance(node,ast.FunctionDef) and node.name=='subscribe')
        subscriptions=[]
        app=SimpleNamespace(get_post_update_event_stream=lambda:SimpleNamespace(create_subscription_to_pop=lambda fn,**_:subscriptions.append(fn)))
        scope={'record':record,'app':app,'_update_warning':update};exec(compile(ast.Module(body=[subscribe],type_ignores=[]),'actual-post-update-subscription','exec'),scope)
        def control(_):calls.append('control');f.value['visible']=True
        scope['subscribe'](control);self.assertEqual(len(subscriptions),1);subscriptions[0](None)
        self.assertEqual(calls,['media','control','borrow']);self.assertIs(record.warning.service,f.service);self.assertTrue(record.warning.visible)
        snapshot=module.get_warning_view_status();self.assertEqual(snapshot,{'owned':True,'visible':True,'failed':False});snapshot['visible']=False
        self.assertTrue(module.get_warning_view_status()['visible'])
        owned=record.warning;subscriptions[0](None);self.assertIs(record.warning,owned);self.assertEqual(f.calls.count('construct'),1)
        record.media.core.is_xr_enabled=lambda:False;subscriptions[0](None)
        self.assertFalse(owned.visible);self.assertFalse(record.stop_started)
        record.media.core.is_xr_enabled=lambda:True;subscriptions[0](None)
        self.assertTrue(owned.visible);self.assertEqual(f.calls.count('construct'),1)
        owned.view.destroy=lambda:f.calls.append('destroy')
        original_close=owned.close
        def close():calls.append('warning_close');return original_close()
        owned.close=close;module._shutdown(record);state.extension.__dict__.clear()
        self.assertFalse(owned.cleanup_complete);self.assertFalse(record.quarantined)
        f.fabric.clear();state.future.set_result(True);await asyncio.sleep(0)
        self.assertLess(calls.index('warning_close'),calls.index('stop'));self.assertIsNone(module._active);self.assertEqual(f.fabric,set())
        failed=shutdown_fixture();failed.record.warning=SimpleNamespace(close=lambda:False)
        failed.module._shutdown(failed.record);failed.future.set_result(True);await asyncio.sleep(0)
        self.assertTrue(failed.record.quarantined);self.assertIs(failed.module._active,failed.record)
        for facts in (dict(profile_owned=True,stopping=False,failed=True),
                      dict(profile_owned=True,stopping=True,failed=False),
                      dict(profile_owned=False,stopping=False,failed=False)):
            fatal=shutdown_fixture();f=view_fixture();fatal.record.warning=make_view(f)
            fatal.record.media.status=lambda:facts
            fatal.module._update_warning(fatal.record)
            self.assertTrue(fatal.record.stop_started);self.assertTrue(fatal.record.warning.closed)
            self.assertEqual(fatal.calls,['gateway_shutdown','media_stop'])
            fatal.future.set_result(True);await asyncio.sleep(0)
            self.assertTrue(fatal.record.quarantined)
        failed=shutdown_fixture();f=view_fixture();failed.record.media=record.media
        failed.record.media.stop=lambda:failed.future
        failed.record.media.stage=f.stage;failed.record.media.stage_getter=lambda:f.stage
        failed.record.warning=make_view(f);f.value['text']='x'*513
        failed.module._update_warning(failed.record,accessor=lambda:(f.service,f.stage),window_getter=lambda:f.window)
        self.assertTrue(failed.record.stop_started);self.assertEqual(failed.calls,['gateway_shutdown'])
        failed.future.set_result(True);await asyncio.sleep(0)
        self.assertTrue(failed.record.quarantined);self.assertIs(failed.module._active,failed.record)

    async def test_warning_view_preserves_media_settings_empty_gui_and_all_wire_contracts(self):
        import hashlib,json,tomllib
        checkpoint=json.loads((ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json').read_text())
        protected=[name for name in checkpoint['files'] if name.startswith(('clients/','app_exts/llmpda.xr.gateway/')) or name.endswith('/media.py')]
        self.assertGreater(len(protected),20)
        # Root-reviewed SDK diagnostic and program-restoration guard, 2026-10-11, same cycle17.
        overrides={
            'clients/xr_participant/app.js':'926b01f50c6634c75c7b9ce6585999252d7d61a12d0701eee65eb68fa1730cfe',
            'clients/xr_participant/interaction.js':'c0ce9e2a674d784f5c97c5382b1385c95a9e4c663632230a8a27f0f436f75911',
            'clients/xr_participant/media.js':'fccb2e16a96bab448783ef30bbadf4a80a58b81257c8143f748dd51f3f1393c5',
            'clients/xr_participant/panel.js':'e13a176fe6c13ad1e117aa28a8847301f0ee1a9f7e1cb900db023a6eb1bb01df',
            'clients/xr_participant/tests/app.test.mjs':'c7ac0291e23ba48afed571a4fa8396143a7d7fc5fd6fb9713c878e513ce9cf7d',
            'clients/xr_participant/tests/input.test.mjs':'bbf4116d6beba8de1b15d0dbb1f96c133a8ed6fdd9a760915d310a506b80cbe0',
            'clients/xr_participant/tests/media.test.mjs':'0872b956a42378a8e1cf535aac608b47cccafe457f41b79f51d7b972ebbe7c5c',
            'clients/xr_participant/tests/security.test.mjs':'e65d6a952948a0a71352d7f1d17a9632faa2c5eec4a70ceafd69d08b84732393',
        }
        # TASK-0036 r1: researcher-approved presentation/copy/test scope only.
        # Preserve every protected file and native/gateway assertion below.
        overrides.update({
            'clients/xr_participant/app.js':'2b8c83c420ede549c1c5e93315a4c9db46f33ed2f98629db04e118dc262e0066',
            'clients/xr_participant/media.js':'b77e325ab5dabb99a91ae364c71eaecf8d8758b112fa39f9920e45e7f2248532',
            'clients/xr_participant/panel.js':'6aa99f0650a39cdafc6abf3bf57a823852f7bd0a57dbebb5d4624a85fb953d12',
            'clients/xr_participant/copy.js':'0e189a60f55c0ec1c013f54b5eb64a279484d598390a270187d4d662d41b665b',
            'clients/xr_participant/README.md':'224f9c36d4da874cdf186dba5300dde967b17a65eaa0f733d8236ce6e18d1cc9',
            'clients/xr_participant/tests/app.test.mjs':'94db91a15f7692bc86393c91f40cdb034a12c099f3c5559ffc1b6b79d16d217a',
            'clients/xr_participant/tests/security.test.mjs':'a6e10937f7ee9acb6aa2cf6ae94fec299fbbb031315de7f41910bd940c9e26df',
        })
        self.assertTrue(overrides.keys()<=set(protected))
        for name in protected:self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),overrides.get(name,checkpoint['files'][name]['sha256']),name)
        config=tomllib.loads((PARTICIPANT/'config/extension.toml').read_text())
        self.assertEqual(config['dependencies']['omni.kit.scene_view.xr'],{'version':'1.0.4','exact':True})
        self.assertNotIn('omni.kit.scene_view.xr_utils',config['dependencies'])
        f=native_media_fixture()
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
        self.assertEqual(f.values[GUI],{});self.assertEqual(f.owner.status()['setting_count'],17)
        self.assertTrue(await f.owner.stop())

    async def test_opt_in_accessor_borrows_same_editor_service_without_panel(self):
        editor,stage,created=editor_fixture();self.assertEqual(editor.get_existing_study_service(),(None,None))
        service,identity=editor.ensure_existing_study_service();self.assertIs(identity,stage[0]);self.assertIs(service,editor.manager)
        self.assertEqual(editor.ensure_existing_study_service(),(service,identity));self.assertEqual(len(created),1);self.assertEqual(service.mutations,[])
        tree=ast.parse((ROOT/'extension/llm_pda.simulator/llm_pda_simulator/extension.py').read_text(encoding='utf-8'))
        methods=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='ensure_existing_study_service']
        scope={'_active_extension':lambda:SimpleNamespace(ensure_existing_study_service=editor.ensure_existing_study_service)}
        # Exercise the public module delegation with its existing weak publication.
        import weakref
        owner=SimpleNamespace()
        class Owner:
            def ensure_existing_study_service(self):return editor.ensure_existing_study_service()
        owner=Owner();scope={'_published_owner':weakref.ref(owner)}
        function=methods[0];names={n.id for n in ast.walk(function) if isinstance(n,ast.Name)}
        for name in names:
            if name.startswith('_') and name not in scope:scope[name]=weakref.ref(owner)
        exec(compile(ast.Module(body=methods,type_ignores=[]),'public-ensure','exec'),scope)
        self.assertIs(scope['ensure_existing_study_service']()[0],service)
    async def test_unavailable_closed_or_replaced_stage_fails_closed(self):
        editor,stage,created=editor_fixture();original=stage[0];stage[0]=None
        self.assertEqual(editor.ensure_existing_study_service(),(None,None));self.assertEqual(created,[])
        stage[0]=original;service,_=editor.ensure_existing_study_service();stage[0]=object()
        self.assertEqual(editor.ensure_existing_study_service(),(None,None));self.assertEqual(len(created),1)
        stage[0]=original;service.closed=True;self.assertEqual(editor.ensure_existing_study_service(),(None,None))
        editor.manager=None;editor._composition_closed=True;self.assertEqual(editor.ensure_existing_study_service(),(None,None));self.assertEqual(len(created),1)
    async def test_task7_composition_has_single_post_update_owner_and_no_auto_prepare(self):
        modules={name:ModuleType(name) for name in ['omni','omni.ext','omni.kit','omni.kit.app','omni.usd','omni.kit.xr','omni.kit.xr.core','omni.kit.xr.system','omni.kit.xr.system.openxr','carb','carb.settings','carb.dictionary','llm_pda_simulator.extension','llm_pda_simulator.omniverse_world_adapter','llmpda_xr_gateway.extension']}
        for name,module in modules.items():
            if '.' in name and name.rsplit('.',1)[0] in modules:setattr(modules[name.rsplit('.',1)[0]],name.rsplit('.',1)[1],module)
        modules['omni.ext'].IExt=object;subscriptions=[];calls=[];constructed=[];settings_reads=[];service=PreparationService();stage=object()
        class Subscription:
            def __init__(self,callback):self.callback=callback;self.closed=False;subscriptions.append(self)
            def unsubscribe(self):self.closed=True
        class App:
            def get_update_event_stream(self):raise AssertionError('ordinary update forbidden')
            def get_post_update_event_stream(self):return SimpleNamespace(create_subscription_to_pop=lambda callback,**_:Subscription(callback))
        class Gateway:
            def __init__(self,config,accessor,subscribe):constructed.append('gateway');self.sub=subscribe(lambda _:calls.append(accessor()));self.version=config['protocol_version']
            def shutdown(self):self.sub.unsubscribe()
        class Media:
            def __init__(self,*_,**kwargs):
                constructed.append('media');self.updates=0;self.stop_result=True
                self.stage_getter=_[4];self.opened=kwargs['stage_opened']
                self.facts=dict(profile_owned=False,anchor_owned=False,stopping=False,failed=False,setting_count=0,calibrations=0)
            def update(self):self.updates+=1
            def status(self):return self.facts
            def stop(self):
                self.facts['stopping']=True
                future=asyncio.get_running_loop().create_future();future.set_result(self.stop_result);return future
        stage_state=['OPENED'];stage_reads=[]
        modules['omni.usd'].StageState=SimpleNamespace(OPENED='OPENED')
        def get_stage():stage_reads.append('read');return stage
        modules['omni.kit.app'].get_app=lambda:App();modules['omni.usd'].get_context=lambda:SimpleNamespace(get_stage=get_stage,get_stage_state=lambda:stage_state[0])
        modules['omni.kit.xr.core'].XRCore=modules['omni.kit.xr.core'].XRSettings=SimpleNamespace(get_singleton=lambda:object())
        registry=[{'type':'cloudxr-webrtc'}]
        modules['omni.kit.xr.system.openxr'].get_available_runtime_services=lambda:registry
        modules['carb.settings'].get_settings=lambda:(settings_reads.append('settings'),object())[1];modules['llm_pda_simulator.extension'].ensure_existing_study_service=lambda:(service,stage)
        modules['carb.dictionary'].get_dictionary=lambda:object();modules['carb.dictionary'].ItemType=ItemTypes
        modules['llm_pda_simulator.omniverse_world_adapter'].load_scene_interface_manifest=lambda _:object();modules['llmpda_xr_gateway.extension'].GatewayOwner=Gateway
        with patch.dict(sys.modules,modules),patch.dict('os.environ',{'LLMPDA_XR_INTERFACE_CONFIG':'external'},clear=True):
            spec=importlib.util.spec_from_file_location('llmpda_xr_participant._composition_test',PARTICIPANT/'llmpda_xr_participant/extension.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            with patch.object(module,'MediaOwner',Media),patch.object(module,'interface_config',side_effect=lambda _:({},dict(protocol_version=4))):
                self.assertIsNone(module.get_media_status())
                for unavailable in ([],[{'type':'cloudxr'}],[{'type':'CloudXR WebRTC'}],None,[{}]):
                    registry=unavailable;owner=module.ParticipantExtension();owner.on_startup('test')
                    self.assertEqual(owner.failure_code,'unavailable');self.assertIsNone(owner.media);self.assertIsNone(owner.gateway)
                    self.assertEqual(constructed,[]);self.assertEqual(subscriptions,[]);self.assertEqual(settings_reads,[])
                    self.assertIsNone(module.get_media_status())
                with patch.object(modules['omni.kit.xr.system.openxr'],'get_available_runtime_services',side_effect=RuntimeError('unavailable')):
                    owner=module.ParticipantExtension();owner.on_startup('test');self.assertEqual(owner.failure_code,'unavailable')
                    self.assertEqual(constructed,[]);self.assertEqual(settings_reads,[])
                for registry in ([{'type':'cloudxr-webrtc'}],[{'type':'cloudxr'},{'type':'cloudxr-webrtc'}],[{'type':'cloudxr-webrtc'}]):
                    owner=module.ParticipantExtension();owner.on_startup('test');self.assertIsNone(owner.failure_code);self.assertEqual(owner.gateway.version,4)
                    for not_open in ('OPENING','CLOSING','CLOSED'):
                        stage_state[0]=not_open;before_reads=len(stage_reads)
                        self.assertFalse(owner.media.opened());self.assertIsNone(owner.media.stage_getter());self.assertEqual(len(stage_reads),before_reads)
                    stage_state[0]='OPENED';self.assertTrue(owner.media.opened());self.assertIs(owner.media.stage_getter(),stage)
                    self.assertEqual(sum(not x.closed for x in subscriptions),1);subscriptions[-1].callback(None);self.assertIs(calls[-1][0],service)
                    facts=module.get_media_status();self.assertEqual(facts,owner.media.facts);self.assertIsNot(facts,owner.media.facts)
                    self.assertIsNot(module.get_media_status(),facts);facts['failed']=True;facts['extra']=object()
                    self.assertFalse(module.get_media_status()['failed']);self.assertNotIn('extra',module.get_media_status())
                    owner.media.facts['failed']=True;self.assertTrue(module.get_media_status()['failed']);owner.media.facts['failed']=False
                    with patch.object(owner.media,'status',side_effect=RuntimeError('private')):self.assertIsNone(module.get_media_status())
                    with patch.object(owner.media,'status',return_value={**owner.media.facts,'owner':owner}):self.assertIsNone(module.get_media_status())
                    with patch.object(owner.media,'status',return_value={**owner.media.facts,'setting_count':object()}):self.assertIsNone(module.get_media_status())
                    count=len(constructed);duplicate=module.ParticipantExtension();duplicate.on_startup('test')
                    self.assertEqual(duplicate.failure_code,'unavailable');self.assertEqual(len(constructed),count)
                    retained_media=owner.media
                    owner.on_shutdown();owner.__dict__.clear()
                    subscriptions[-1].callback(None);self.assertGreater(retained_media.updates,0)
                    await asyncio.sleep(0);self.assertIsNone(module._active)
                    self.assertIsNone(module.get_media_status())
                self.assertTrue(all(x.closed for x in subscriptions));self.assertEqual(service.mutations,[])
                self.assertEqual(constructed,['media','gateway']*3)
                owner=module.ParticipantExtension();owner.on_startup('test');owner.media.stop_result=False;owner.media.facts['failed']=True
                owner.on_shutdown();self.assertTrue(module.get_media_status()['stopping']);await asyncio.sleep(0)
                self.assertIs(module._active,owner._owner);self.assertTrue(module.get_media_status()['failed'])
                self.assertTrue(all(x.closed for x in subscriptions));self.assertEqual(service.mutations,[])
    async def test_media_view_only_anchor_and_owned_setting_cleanup(self):
        identity=((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1))
        self.assertIs(rigid(identity),identity)
        with self.assertRaises(ValueError):rigid(((2,0,0,0),*identity[1:]))

        class Context:
            """Offline public contract: independently delivered targeted frame events."""
            def __init__(self):
                self.stage_id=17;self.events=asyncio.Queue();self.entered=asyncio.Event()
                self.unwound=False;self.calls=[];self.received=0;self.admit=None
            def get_stage_id(self):return self.stage_id
            async def next_frame_async(self,viewport,n_frames=1):
                self.calls.append((viewport,n_frames));self.admit();self.entered.set()
                try:
                    while self.received<n_frames:
                        receipt=await self.events.get()
                        if isinstance(receipt,BaseException):raise receipt
                        if receipt==viewport.frame_info.get('viewport_handle'):self.received+=1
                finally:self.unwound=True

        class Viewport:
            def __init__(self,context):
                self.usd_context=context;self.usd_context_name='';self.id='main'
                self.frame_info={'viewport_handle':41}

        def fixture(prior_runtime=None,external_runtime=None,readback_failure=False):
            values={'/xr/persistence/enabled':False};calls=[];writes=[];active=[False];stage=[approved_stage()]
            runtime='/xr/system/openxr/runtime'
            if prior_runtime is not None:values[runtime]=prior_runtime
            def write(key,value):
                writes.append((key,value))
                if not (readback_failure and key==runtime):values[key]=value
            settings,dictionary=carb_adapter(values,write)
            head=SimpleNamespace(get_pose_desc=lambda:SimpleNamespace(validity_flags=3,pose_matrix=identity))
            def enable(name):
                self.assertEqual(writes[0],(runtime,'cloudxr-webrtc'))
                self.assertEqual(values[runtime],'cloudxr-webrtc')
                self.assertTrue(all(settings.get(path)==value for path,value in owner.owned.items() if path!=GUI))
                self.assertEqual(settings.get(GUI),{});self.assertEqual(owner.owned[GUI],('empty_dictionary',()))
                calls.append(('enable',name));active[0]=True
            core=SimpleNamespace(is_xr_enabled=lambda:active[0],get_profile=lambda _:SimpleNamespace(get_persistent_path=lambda:'/xr/profile/vr/'),
                request_enable_profile=enable,
                request_disable_profile=lambda:(calls.append('disable'),active.__setitem__(0,False)),
                get_input_device=lambda _:head,schedule_teleport_to_view=lambda path,matrix:calls.append(('anchor',path)),detach_stage_anchor=lambda:calls.append('detach'))
            xr=SimpleNamespace(get_setting_location=lambda token:'/xr/system/openxr/runtime' if isinstance(token,str) else '/xr/profile/vr/'+token[0].replace('profile/persistent/','').replace('profile/',''))
            owner=MediaOwner(core,xr,settings,None,lambda:stage[0],SimpleNamespace(root_layer='highway_v4_physics.usda'),resolver=lambda *_:('/ego',identity),dictionary=dictionary,item_types=ItemTypes)
            self.assertIs(owner.render_barrier,participant_media.render_completion)
            if readback_failure:
                owner.render_barrier=lambda:asyncio.sleep(0)
                owner.update();owner.update()
                self.assertTrue(owner.failed);self.assertFalse(owner.profile);self.assertFalse(active[0])
                self.assertEqual(calls,[]);self.assertEqual(writes,[(runtime,'cloudxr-webrtc')])
                return owner,values,writes
            owner.update();owner.update();self.assertEqual(owner.calibrations,1)
            self.assertEqual(values[runtime],'cloudxr-webrtc');self.assertEqual(calls.count(('enable','vr')),1)
            if external_runtime is not None:values[runtime]=external_runtime
            values['/xr/profile/vr/tooltips/visible']='external change'
            context=Context();viewport=Viewport(context);current=[viewport]
            self.assertFalse(hasattr(viewport,'next_frame_async'))
            def admitted():
                self.assertFalse(active[0]);self.assertFalse(owner.profile)
                self.assertEqual(owner.owned,{})
                self.assertEqual(calls[-2:],['disable','detach'])
                expected={'/xr/persistence/enabled':False,'/xr/profile/vr/tooltips/visible':'external change'}
                restored=external_runtime if external_runtime is not None else prior_runtime
                if restored is not None:expected[runtime]=restored
                self.assertEqual(values,expected)
            context.admit=admitted
            utility=ModuleType('omni.kit.viewport.utility')
            def get_active_viewport(*,usd_context_name):
                self.assertEqual(usd_context_name,'');return current[0]
            utility.get_active_viewport=get_active_viewport
            return owner,context,viewport,current,utility,active,stage

        # Ignored/failed runtime readback never reaches native profile enable.
        for prior_runtime in (None,'cloudxr'):
            owner,values,writes=fixture(prior_runtime=prior_runtime,readback_failure=True)
            self.assertTrue(await owner.stop());self.assertTrue(owner.failed)
            self.assertEqual(values.get('/xr/system/openxr/runtime'),prior_runtime);self.assertEqual(owner.owned,{})

        # The prior native selection is restored only while the setting is owned.
        for external_runtime in (None,'external-runtime'):
            owner,context,viewport,current,utility,active,stage=fixture(prior_runtime='cloudxr',external_runtime=external_runtime)
            with patch.dict(sys.modules,{'omni.kit.viewport.utility':utility}):
                task=owner.stop()
                async with asyncio.timeout(1):await context.entered.wait()
                context.events.put_nowait(41);context.events.put_nowait(41);self.assertTrue(await task)
            self.assertTrue(context.unwound);self.assertFalse(owner.cleanup_failed)

        # Normal receipt, replacement before admission, and already-closed stage.
        for stage_id in (17,99,0):
            with self.subTest(entry_stage_id=stage_id):
                owner,context,viewport,current,utility,active,stage=fixture()
                context.stage_id=stage_id
                if stage_id!=17:stage[0]=None if stage_id==0 else object()
                with patch.dict(sys.modules,{'omni.kit.viewport.utility':utility}):
                    task=owner.stop()
                    async with asyncio.timeout(1):await context.entered.wait()
                    self.assertEqual(context.calls,[(viewport,2)]);self.assertFalse(task.done())
                    context.events.put_nowait(999);context.events.put_nowait(41)
                    await asyncio.sleep(0);self.assertFalse(task.done());self.assertEqual(context.received,1)
                    context.events.put_nowait(41);self.assertTrue(await task)
                self.assertTrue(context.unwound);self.assertFalse(owner.cleanup_failed)

        for defect in ('none','expired','missing_handle','wrong_context_name','missing_context'):
            with self.subTest(admission_failure=defect):
                owner,context,viewport,current,utility,active,stage=fixture()
                if defect=='none':current[0]=None
                elif defect=='expired':current[0]=weakref.proxy(viewport);del viewport;gc.collect()
                elif defect=='missing_handle':viewport.frame_info={}
                elif defect=='wrong_context_name':viewport.usd_context_name='other'
                elif defect=='missing_context':viewport.usd_context=None
                with patch.dict(sys.modules,{'omni.kit.viewport.utility':utility}):self.assertFalse(await owner.stop())
                self.assertTrue(owner.cleanup_failed);self.assertEqual(context.calls,[])

        defects=('stage','closed_stage','context','viewport','viewport_id','context_name','handle','lost',
                 'expired','renderer_exception','cancel','timeout','reenabled')
        for defect in defects:
            with self.subTest(receipt_failure=defect):
                owner,context,viewport,current,utility,active,stage=fixture()
                # Hold only a proxy in production when exercising expiration.
                if defect=='expired':current[0]=weakref.proxy(viewport)
                pending_before=asyncio.all_tasks()
                timeout_patch=contextlib.nullcontext()
                if defect=='timeout':
                    real_wait_for=asyncio.wait_for
                    async def immediate_timeout(awaitable,timeout):
                        self.assertEqual(timeout,5)
                        return await real_wait_for(awaitable,.001)
                    timeout_patch=patch.object(participant_media.asyncio,'wait_for',side_effect=immediate_timeout)
                with patch.dict(sys.modules,{'omni.kit.viewport.utility':utility}),timeout_patch:
                    task=owner.stop()
                    async with asyncio.timeout(1):await context.entered.wait()
                    self.assertFalse(task.done());self.assertEqual(context.calls[0][1],2)
                    if defect=='stage':context.stage_id=99
                    elif defect=='closed_stage':context.stage_id=0
                    elif defect=='context':viewport.usd_context=Context()
                    elif defect=='viewport':current[0]=Viewport(context)
                    elif defect=='viewport_id':viewport.id='replacement'
                    elif defect=='context_name':viewport.usd_context_name='other'
                    elif defect=='handle':viewport.frame_info={'viewport_handle':42}
                    elif defect=='lost':current[0]=None
                    elif defect=='expired':del viewport;gc.collect()
                    elif defect=='renderer_exception':context.events.put_nowait(RuntimeError('renderer failed'))
                    elif defect=='cancel':task.cancel()
                    elif defect=='timeout':pass  # Real wait_for cancels and awaits its child.
                    elif defect=='reenabled':active[0]=True
                    if defect not in {'renderer_exception','cancel','timeout'}:
                        context.events.put_nowait(42 if defect=='handle' else 41)
                        context.events.put_nowait(42 if defect=='handle' else 41)
                    self.assertFalse(await task)
                self.assertTrue(context.unwound);self.assertTrue(owner.failed);self.assertTrue(owner.cleanup_failed)
                self.assertFalse(owner.stopping)
                self.assertEqual(asyncio.all_tasks()-pending_before,set())

    async def test_media_waits_zero_owned_until_exact_opened_scene(self):
        f=native_media_fixture()
        anonymous=SimpleNamespace(GetRootLayer=lambda:SimpleNamespace(anonymous=True,realPath=''))
        wrong=SimpleNamespace(GetRootLayer=lambda:SimpleNamespace(anonymous=False,realPath=str(ROOT/'other/highway_v4_physics.usda')))
        for stage,opened,phase in ((None,True,'waiting_stage'),(anonymous,True,'waiting_root'),(wrong,True,'waiting_root'),
                                   (f.approved,False,'waiting_open')):
            f.stage[0]=stage;f.opened[0]=opened;f.owner.update();f.owner.update()
            self.assertEqual(f.owner.diagnostics()['phase'],phase);self.assertFalse(f.owner.failed)
            self.assertEqual(f.calls,[]);self.assertEqual(f.owner.owned,{});self.assertFalse(f.owner.profile)
        f.stage[0]=f.approved;f.opened[0]=True
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update();f.owner.update()
        self.assertEqual(f.calls.count(('enable','vr')),1);self.assertEqual(f.calls.count(('anchor',)),1)
        self.assertTrue(f.owner.diagnostics()['scene_admitted']);self.assertFalse(f.owner.failed)
        self.assertTrue(await f.owner.stop())

    async def test_media_approved_root_malformed_fails_and_never_reopens(self):
        for defect in ('units','roles','prim','kind','parent','matrix'):
            with self.subTest(defect=defect):
                f=native_media_fixture()
                if defect=='units':f.approved.units=2
                elif defect=='roles':f.contract.roles=[]
                elif defect=='prim':f.approved.prims.pop('/ego/camera')
                elif defect=='kind':f.approved.prims['/ego/camera'].kind='Xform'
                elif defect=='parent':f.approved.prims['/ego/camera'].parent=f.approved.prims['/ego/camera']
                else:f.approved.prims['/ego'].matrix=((2,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1))
                with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
                self.assertTrue(f.owner.failed);self.assertEqual(f.calls,[]);self.assertTrue(await f.owner.stop())
                record=f.owner.diagnostics();self.assertEqual(record['failure_phase'],'scene_validation');self.assertEqual(record['failure_reason'],'scene_invalid')
                self.assertFalse(record['scene_admitted']);f.stage[0]=native_media_fixture().approved
                f.owner.update();self.assertEqual(f.calls,[]);self.assertEqual(f.owner.diagnostics(),record)

    async def test_media_owned_stage_loss_is_terminal(self):
        for loss in ('closed','replaced','closing','access_error'):
            with self.subTest(loss=loss):
                f=native_media_fixture()
                with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
                if loss=='closed':f.stage[0]=None
                elif loss=='replaced':f.stage[0]=native_media_fixture().approved
                elif loss=='closing':f.opened[0]=False
                else:f.owner.stage_getter=lambda:(_ for _ in ()).throw(RuntimeError('SECRET'))
                f.owner.update();self.assertTrue(await f.owner.stop());self.assertTrue(f.owner.failed)
                self.assertEqual(f.owner.diagnostics()['failure_reason'],'stage_access' if loss=='access_error' else 'stage_changed')
                self.assertEqual(f.calls.count(('enable','vr')),1);self.assertEqual(f.calls.count(('disable',)),1)
                self.assertEqual(f.owner.owned,{});self.assertEqual(f.values,{'/xr/persistence/enabled':False})
                f.stage[0]=f.approved;f.opened[0]=True;f.owner.update();self.assertEqual(f.calls.count(('enable','vr')),1)

    async def test_media_plan_guards_and_first_failure_diagnostics_are_stable(self):
        for defect in ('persistence','runtime_path','profile_path','token_path','duplicate','readback','partial_write'):
            with self.subTest(defect=defect):
                f=native_media_fixture();scope=contextlib.nullcontext()
                if defect=='persistence':f.values['/xr/persistence/enabled']=True
                elif defect=='runtime_path':f.xr.get_setting_location=lambda _:'/persistent/xr/system/openxr/runtime'
                elif defect=='profile_path':f.core.get_profile=lambda _:SimpleNamespace(get_persistent_path=lambda:'/persistent/xr/profile/vr/')
                elif defect=='token_path':
                    original=f.xr.get_setting_location;f.xr.get_setting_location=lambda token:original(token) if isinstance(token,str) else '/wrong'
                elif defect=='duplicate':scope=patch.object(participant_media,'VALUES',SimpleNamespace(items=lambda:[('gui/layers',[]),('gui/layers',[])]))
                elif defect=='readback':f.settings.set=lambda *_:None
                else:
                    original=f.settings.set
                    def partial(key,value):
                        if key.endswith('/system/display'):raise RuntimeError('SECRET-setting')
                        original(key,value)
                    f.settings.set=partial
                with patch.dict(sys.modules,{'pxr':f.pxr}),scope:f.owner.update()
                self.assertTrue(f.owner.failed);self.assertNotIn(('enable','vr'),f.calls)
                expected='settings_write' if defect in ('readback','partial_write') else 'plan_resolution'
                first=f.owner.diagnostics();self.assertEqual(first['failure_phase'],expected)
                self.assertEqual(first['failure_reason'],'settings_readback' if defect=='readback' else 'settings_operation' if defect=='partial_write' else 'plan_path_mismatch')
                self.assertTrue(await f.owner.stop());self.assertEqual(f.owner.diagnostics()['failure_phase'],expected)
                self.assertEqual(f.owner.owned,{});self.assertNotIn('SECRET',repr(f.owner.diagnostics()))

    async def test_media_diagnostics_copies_fixed_scalars_without_changing_status(self):
        # Execute the actual public accessors without importing native modules.
        tree=ast.parse((PARTICIPANT/'llmpda_xr_participant/extension.py').read_text(encoding='utf-8'))
        methods=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in ('get_media_status','get_media_diagnostics')]
        scope={'_active':None,'PHASES':participant_media.PHASES,'REASONS':participant_media.REASONS}
        exec(compile(ast.Module(body=methods,type_ignores=[]),'public-media-diagnostics','exec'),scope)
        self.assertIsNone(scope['get_media_diagnostics']());f=native_media_fixture();scope['_active']=SimpleNamespace(media=f.owner)
        original=f.owner.status();record=scope['get_media_diagnostics']()
        self.assertEqual(set(record),{'phase','failure_phase','failure_reason','scene_admitted','cleanup_failed'})
        record['phase']='SECRET';self.assertEqual(scope['get_media_diagnostics']()['phase'],'waiting_stage')
        self.assertEqual(scope['get_media_status'](),original)
        for bad in ({**f.owner.diagnostics(),'extra':object()},{**f.owner.diagnostics(),'scene_admitted':1},{**f.owner.diagnostics(),'phase':'SECRET'}):
            with patch.object(f.owner,'diagnostics',return_value=bad):self.assertIsNone(scope['get_media_diagnostics']())
        with patch.object(f.owner,'diagnostics',side_effect=RuntimeError('SECRET')):
            self.assertIsNone(scope['get_media_diagnostics']());self.assertEqual(scope['get_media_status'](),original)
        self.assertTrue(await f.owner.stop());self.assertEqual(scope['get_media_diagnostics']()['phase'],'closed')
        scope['_active']=None;self.assertIsNone(scope['get_media_diagnostics']())

    async def test_media_diagnostics_never_mask_settings_cleanup_failure(self):
        f=native_media_fixture()
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
        # A terminal owned-setting failure precedes an independent cleanup failure.
        f.values['/xr/profile/vr/tools/layout']='external'
        f.settings.destroy_item=lambda _:(_ for _ in ()).throw(RuntimeError('SECRET-cleanup'))
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
        first=f.owner.diagnostics();self.assertEqual(first['failure_phase'],'owned_settings')
        self.assertFalse(await f.owner.stop());record=f.owner.diagnostics()
        self.assertEqual(record['failure_reason'],'owned_settings_changed');self.assertEqual(record['failure_phase'],'owned_settings')
        self.assertTrue(record['cleanup_failed']);self.assertEqual(record['phase'],'failed');self.assertNotIn('SECRET',repr(record))
        g=native_media_fixture()
        with patch.dict(sys.modules,{'pxr':g.pxr}):g.owner.update()
        g.owner.render_barrier=lambda:(_ for _ in ()).throw(RuntimeError('SECRET-barrier'))
        self.assertFalse(await g.owner.stop());self.assertEqual(g.owner.diagnostics()['failure_reason'],'cleanup_operation')
        self.assertEqual(g.calls.count(('disable',)),1);self.assertEqual(g.owner.owned,{})

    async def test_gui_layers_typed_empty_readback_preserves_scalar_checks(self):
        f=native_media_fixture()
        f.settings.set(GUI,[]);self.assertIsNone(f.settings.get(GUI));self.assertIsNone(f.settings.get_settings_dictionary(GUI))
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update();f.owner.update()
        self.assertFalse(f.owner.failed);self.assertEqual(len(f.owner.owned),17)
        self.assertEqual(f.settings.typed_writes,[(GUI,[])]);self.assertEqual(f.values[GUI],{})
        self.assertEqual(f.calls.count(('enable','vr')),1);self.assertEqual(len(f.dictionary.live),0)
        self.assertTrue(await f.owner.stop());self.assertNotIn(GUI,f.values)
        g=native_media_fixture();original=g.settings.set
        def mismatch(path,value):original(path,'mismatch' if path.endswith('/system/display') else value)
        g.settings.set=mismatch
        with patch.dict(sys.modules,{'pxr':g.pxr}):g.owner.update()
        self.assertTrue(g.owner.failed);self.assertEqual(g.settings.typed_writes,[])
        self.assertEqual(g.owner.failure_details()['setting_ordinal'],2);self.assertTrue(await g.owner.stop())

    async def test_gui_layers_missing_readback_is_not_owned_empty(self):
        f=native_media_fixture();f.settings.set_string_array=lambda path,_:f.values.pop(path,None)
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
        self.assertTrue(f.owner.failed);self.assertNotIn(('enable','vr'),f.calls)
        detail=f.owner.failure_details();self.assertEqual(detail['setting_ordinal'],8)
        self.assertEqual(detail['setting_operation'],'readback');self.assertEqual(detail['item_type'],'MISSING')
        self.assertIsNone(f.owner.owned[GUI]);self.assertFalse(await f.owner.stop())
        self.assertIn(GUI,f.owner.owned);self.assertNotIn(GUI,f.values);self.assertEqual(len(f.dictionary.live),0)

    async def test_gui_layers_restores_missing_empty_and_nonempty_snapshots(self):
        for prior in (None,{},['controllers','tooltips'],('controllers','tooltips')):
            with self.subTest(prior_type=type(prior).__name__):
                f=native_media_fixture()
                if prior is not None:f.values[GUI]=prior
                with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
                self.assertFalse(f.owner.failed);self.assertEqual(f.values[GUI],{})
                # A same-effective-empty foreign write is indistinguishable by this contract.
                f.settings.set_string_array(GUI,[])
                task=f.owner.stop();self.assertIs(f.owner.stop(),task);self.assertTrue(await task)
                self.assertEqual(f.calls.count(('disable',)),1)
                self.assertEqual(f.values.get(GUI),list(prior) if type(prior) is tuple else prior)
                self.assertEqual(f.owner.owned,{});self.assertEqual(len(f.dictionary.live),0)

    async def test_gui_layers_preserves_foreign_missing_nonempty_and_malformed_values(self):
        for foreign in (None,['foreign'],{'nested':object()}):
            with self.subTest(foreign_type=type(foreign).__name__):
                f=native_media_fixture();f.values[GUI]=['controllers']
                with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
                if foreign is None:f.values.pop(GUI)
                else:f.values[GUI]=foreign
                before=len(f.settings.typed_writes);result=await f.owner.stop()
                self.assertEqual(len(f.settings.typed_writes),before)
                self.assertIs(f.values.get(GUI),foreign);self.assertEqual(len(f.dictionary.live),0)
                if type(foreign) is dict:
                    self.assertFalse(result);self.assertIn(GUI,f.owner.owned)
                    self.assertEqual(f.owner.failure_details()['cleanup_restore_ordinal'],8)
                else:self.assertTrue(result);self.assertEqual(f.owner.owned,{})

    async def test_gui_layers_rejects_mixed_scalar_and_oversize_snapshot(self):
        malformed=[True,1,'controllers',['valid',1],[['nested']],['x'*257],['x']*65,['\ud800'],{'key':'value'}]
        for prior in malformed:
            with self.subTest(kind=type(prior).__name__):
                f=native_media_fixture();f.values[GUI]=prior
                with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
                self.assertTrue(f.owner.failed);self.assertEqual(f.settings.typed_writes,[])
                self.assertTrue(await f.owner.stop());self.assertIs(f.values[GUI],prior)
                detail=f.owner.failure_details();self.assertEqual(detail['setting_ordinal'],8)
                self.assertEqual(detail['setting_operation'],'snapshot');self.assertEqual(len(f.dictionary.live),0)
                self.assertNotIn('controllers',repr(detail))
        for defect in ('inconsistent','count','access'):
            f=native_media_fixture();f.values[GUI]=['valid']
            if defect=='inconsistent':f.settings.get_settings_dictionary=lambda _:None
            elif defect=='count':f.dictionary.get_item_child_count=lambda _:False
            else:f.dictionary.is_accessible_as_array_of=lambda *_:False
            with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
            self.assertTrue(f.owner.failed);self.assertTrue(await f.owner.stop());self.assertEqual(f.settings.typed_writes,[])

    async def test_gui_layers_failed_write_and_restore_keep_truthful_ownership(self):
        for partial in (False,True):
            f=native_media_fixture();write=f.settings.set_string_array
            def broken(path,value):
                if partial:write(path,value)
                raise RuntimeError('SECRET-write')
            f.settings.set_string_array=broken
            with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
            self.assertFalse(await f.owner.stop());self.assertIn(GUI,f.owner.owned)
            detail=f.owner.failure_details();self.assertEqual(detail['setting_operation'],'write')
            self.assertEqual(detail['cleanup_phase'],'setting_restore');self.assertEqual(detail['cleanup_restore_ordinal'],8)
            self.assertNotIn('SECRET',repr(detail));self.assertEqual(len(f.dictionary.live),0)
        g=native_media_fixture();g.values[GUI]=['controllers']
        with patch.dict(sys.modules,{'pxr':g.pxr}):g.owner.update()
        g.settings.set_string_array=lambda *_:(_ for _ in ()).throw(RuntimeError('SECRET-restore'))
        self.assertFalse(await g.owner.stop());self.assertEqual(g.values[GUI],{})
        self.assertIn(GUI,g.owner.owned);self.assertEqual(g.owner.failure_details()['setting_operation'],'restore')
        self.assertEqual(g.owner.failure_details()['cleanup_error_name'],'RuntimeError')

    async def test_media_failure_details_latches_primary_and_separates_cleanup(self):
        f=native_media_fixture()
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
        f.values['/xr/profile/vr/system/display']='foreign'
        f.settings.destroy_item=lambda _:(_ for _ in ()).throw(RuntimeError('SECRET-cleanup'))
        with patch.dict(sys.modules,{'pxr':f.pxr}):f.owner.update()
        primary=f.owner.failure_details();self.assertEqual(primary['setting_ordinal'],2)
        self.assertEqual(primary['setting_operation'],'coherence');self.assertFalse(await f.owner.stop())
        final=f.owner.failure_details();self.assertEqual(final['setting_ordinal'],2)
        self.assertEqual(final['cleanup_restore_ordinal'],1);self.assertEqual(final['cleanup_phase'],'setting_restore')
        for phase in participant_media.CLEANUP_PHASES:
            for error_type in (TimeoutError,asyncio.CancelledError):
                with self.subTest(phase=phase,error=error_type.__name__):
                    g=native_media_fixture()
                    with patch.dict(sys.modules,{'pxr':g.pxr}):g.owner.update()
                    def fail(*_):raise error_type('SECRET')
                    if phase=='disable_request':g.core.request_disable_profile=fail;g.core.is_xr_enabled=lambda:False
                    elif phase=='inactive_wait':
                        g.core.request_disable_profile=lambda:None;g.owner.app=SimpleNamespace(next_update_async=fail)
                    elif phase=='anchor_detach':g.core.detach_stage_anchor=fail
                    elif phase=='setting_restore':g.settings.destroy_item=fail
                    elif phase=='render_barrier':g.owner.render_barrier=fail
                    else:
                        checks=[0]
                        def active():
                            checks[0]+=1
                            if checks[0]==3:fail()
                            return False
                        g.core.is_xr_enabled=active
                    task=g.owner.stop();self.assertIs(g.owner.stop(),task);self.assertFalse(await task)
                    detail=g.owner.failure_details();self.assertEqual(detail['cleanup_phase'],phase)
                    self.assertEqual(detail['cleanup_error_name'],error_type.__name__)
                    self.assertNotIn('SECRET',repr(detail))

    async def test_media_failure_details_accessor_is_bounded_copied_and_unavailable(self):
        tree=ast.parse((PARTICIPANT/'llmpda_xr_participant/extension.py').read_text(encoding='utf-8'))
        functions=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='get_media_failure_details']
        scope={'_active':None,**{name:getattr(participant_media,name) for name in ('FAILURE_FIELDS','SETTING_OPERATIONS','VALUE_TYPES','ITEM_TYPES','CLEANUP_PHASES','ERROR_NAMES')}}
        exec(compile(ast.Module(body=functions,type_ignores=[]),'public-failure-details','exec'),scope)
        read=scope['get_media_failure_details'];self.assertIsNone(read());f=native_media_fixture();scope['_active']=SimpleNamespace(media=f.owner)
        record=read();self.assertEqual(set(record),set(participant_media.FAILURE_FIELDS));self.assertEqual(len(record),10)
        record['setting_ordinal']=True;self.assertIsNone(read()['setting_ordinal']);self.assertIsNot(read(),record)
        for key,bad in [('setting_ordinal',True),('setting_ordinal',0),('setting_ordinal',18),('child_count',66),('cleanup_restore_ordinal',False),('observed_type','SECRET'),('cleanup_error_name','OSError'),('item_type',object())]:
            with patch.object(f.owner,'failure_details',return_value={**f.owner.failure_details(),key:bad}):self.assertIsNone(read())
        with patch.object(f.owner,'failure_details',return_value={**f.owner.failure_details(),'path':'SECRET'}):self.assertIsNone(read())
        with patch.object(f.owner,'failure_details',side_effect=RuntimeError('SECRET')):self.assertIsNone(read())
        self.assertEqual(len(f.owner.status()),6);self.assertEqual(len(f.owner.diagnostics()),5)
        await f.owner.stop();scope['_active']=None;self.assertIsNone(read())

    async def test_shutdown_completion_survives_kit_instance_dictionary_clear(self):
        f=shutdown_fixture();f.extension.on_shutdown();f.extension.__dict__.clear()
        self.assertEqual(f.extension.__dict__,{});self.assertIs(f.module._active,f.record)
        self.assertEqual(f.calls,['gateway_shutdown','media_stop'])
        self.assertEqual(len(f.module.get_media_status()),6);self.assertEqual(len(f.module.get_media_diagnostics()),5)
        self.assertEqual(len(f.module.get_media_failure_details()),10)
        f.future.set_result(True);await asyncio.sleep(0)
        self.assertIsNone(f.module._active);self.assertEqual(f.extension.__dict__,{})
        self.assertIsNone(f.module.get_media_status());self.assertIsNone(f.module.get_media_diagnostics());self.assertIsNone(f.module.get_media_failure_details())

    async def test_shutdown_failure_cancel_exception_retains_stable_owner(self):
        for outcome in ('false','truthy','cancel','exception','gateway','no_media','stop_exception'):
            with self.subTest(outcome=outcome):
                f=shutdown_fixture();media=f.record.media;gateway=f.record.gateway
                if outcome=='gateway':gateway.shutdown=lambda:(_ for _ in ()).throw(RuntimeError('SECRET'))
                if outcome=='no_media':f.record.media=None
                if outcome=='stop_exception':media.stop=lambda:(_ for _ in ()).throw(RuntimeError('SECRET'))
                f.extension.on_shutdown();f.extension.__dict__.clear()
                if outcome=='cancel':f.future.cancel()
                elif outcome=='exception':f.future.set_exception(RuntimeError('SECRET'))
                elif outcome=='false':f.future.set_result(False)
                elif outcome=='truthy':f.future.set_result(1)
                else:f.future.set_result(True)
                await asyncio.sleep(0)
                self.assertIs(f.module._active,f.record);self.assertTrue(f.record.quarantined)
                self.assertEqual(f.record.failure_code,'unavailable');self.assertIs(f.record.gateway,gateway)
                self.assertIs(f.record.media,None if outcome=='no_media' else media)
                self.assertEqual(f.extension.__dict__,{})
                if outcome!='no_media':self.assertEqual(len(f.module.get_media_status()),6)
                else:self.assertIsNone(f.module.get_media_status())
                # A duplicate startup cannot replace a quarantined record or allocate resources.
                with patch.dict('os.environ',{'LLMPDA_XR_INTERFACE_CONFIG':'external'},clear=True):
                    duplicate=f.module.ParticipantExtension();duplicate.on_startup('test')
                self.assertEqual(duplicate.failure_code,'unavailable');self.assertIsNone(duplicate.media);self.assertIs(f.module._active,f.record)

    async def test_shutdown_completion_cannot_release_other_claimant(self):
        f=shutdown_fixture();f.extension.on_shutdown();f.extension.__dict__.clear()
        later=f.module._Ownership();f.module._active=later
        f.future.set_result(True);await asyncio.sleep(0)
        self.assertIs(f.module._active,later);self.assertTrue(f.record.completed)
        f.record.completion(f.future);self.assertIs(f.module._active,later)
        self.assertEqual(f.extension.__dict__,{})

    async def test_shutdown_duplicate_completion_and_reenable_no_duplicate_resources(self):
        f=shutdown_fixture();module=f.module;all_calls=[]
        for index in range(3):
            if index:
                fresh=shutdown_fixture();f=fresh;f.module=module
                module._active=f.record;f.extension=module.ParticipantExtension();f.extension._owner=f.record
            f.extension.on_shutdown();f.extension.on_shutdown()
            callback=f.record.completion;task=f.record.stop_task
            self.assertEqual(f.calls,['gateway_shutdown','media_stop']);f.extension.__dict__.clear()
            unrelated=asyncio.get_running_loop().create_future();unrelated.set_result(True)
            callback(unrelated);self.assertIs(module._active,f.record);self.assertFalse(f.record.completed)
            f.future.set_result(True);await asyncio.sleep(0)
            self.assertIsNone(module._active);callback(task);self.assertIsNone(module._active)
            self.assertEqual(f.extension.__dict__,{});all_calls.extend(f.calls)
        self.assertEqual(all_calls,['gateway_shutdown','media_stop']*3)
