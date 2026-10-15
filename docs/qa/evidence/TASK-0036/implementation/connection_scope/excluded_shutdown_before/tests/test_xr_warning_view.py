import contextlib
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace, ModuleType
import unittest
import weakref
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app_exts/llmpda.xr.participant'))
sys.path.insert(0,str(ROOT/'extension/llm_pda.simulator'))
from llmpda_xr_participant.warning_view import WarningView
from llmpda_xr_participant import warning_view
try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure
StudyService=import_pure('study_service').StudyService


class Context:
    def __enter__(self):return self
    def __exit__(self,*_):return False


def view_fixture():
    calls=[];fabric=set();failures=set();transforms=[];labels=[];widgets=[];frames={}
    def operation(name):
        calls.append(name)
        if name in failures:raise RuntimeError('private fixture detail')
    class Frame(Context):
        def clear(self):operation('frame.clear')
    class Scene(Context):
        def clear(self):operation('scene.clear')
    class View:
        def __init__(self,custom_base_path):
            operation('construct');self.system_path=custom_base_path+'/view';self.base=custom_base_path
            fabric.add(custom_base_path);self.scene=Scene()
        def destroy(self):operation('destroy');fabric.discard(self.base)
    class Widget:
        UpdatePolicy=SimpleNamespace(ALWAYS='always')
        def __init__(self,*size,**kwargs):
            self.size=size;self.kwargs=kwargs;self.visible=kwargs['visible'];self.frame=Frame();widgets.append(self)
    class Label:
        def __init__(self,text,**kwargs):self.text=text;self.kwargs=kwargs;labels.append(self)
    def transform(**kwargs):transforms.append(kwargs);return Context()
    root=SimpleNamespace(ExportToString=lambda:'unchanged root')
    stage=SimpleNamespace(GetPrimAtPath=lambda path:path=='/camera',GetRootLayer=lambda:root,GetSessionLayer=lambda:'session')
    context=SimpleNamespace(get_stage=lambda:stage)
    viewport=SimpleNamespace(usd_context=context,add_scene_view=lambda view:operation('add'),remove_scene_view=lambda view:operation('remove'))
    def frame(name):
        operation('frame');assert name not in frames;frames[name]=Frame();return frames[name]
    window=SimpleNamespace(viewport_api=viewport,get_frame=frame)
    value={'visible':False,'text':'TAKE OVER NOW'}
    service=SimpleNamespace(visual_presentation=lambda:dict(value))
    edits=[]
    def edit(stage,layer):edits.append(layer);return Context()
    api=SimpleNamespace(View=View,Basis=lambda path:('basis',path),fabric_prim=lambda path:path in fabric,
        Usd=SimpleNamespace(EditContext=edit),ui=SimpleNamespace(Label=Label,Alignment=SimpleNamespace(CENTER='center')),
        sc=SimpleNamespace(Widget=Widget,Transform=transform,Matrix44=SimpleNamespace(
            get_translation_matrix=lambda *v:('translation',v),get_scale_matrix=lambda *v:('scale',v))))
    return SimpleNamespace(stage=stage,service=service,window=window,viewport=viewport,value=value,api=api,calls=calls,
                           fabric=fabric,failures=failures,transforms=transforms,labels=labels,widgets=widgets,frames=frames,edits=edits)


def make_view(fixture,units=1):return WarningView(fixture.service,fixture.stage,fixture.window,'/camera',units,api=fixture.api)


def residual_fixture():
    """Public-shaped USD/Fabric roots survive the renderer's public releases."""
    f=view_fixture();f.usd={};f.rt={};f.removals=[];f.reads=[];f.edit_targets=[]
    f.remove_fault=None;f.after_usd_remove=lambda:None
    session=SimpleNamespace(name='original session');f.session=session
    f.current_stage=[f.stage];f.current_session=[session]
    f.viewport.usd_context.get_stage=lambda:f.current_stage[0]
    f.stage.GetSessionLayer=lambda:f.current_session[0]
    f.stage.GetPrimAtPath=lambda path:True if path=='/camera' else f.usd.get(path)

    class Spec:
        def __init__(self,path):
            self.path=path;self.layer=session;self.nameChildren={};self.properties={}
            self.info={'specifier':'def'}
        def ListInfoKeys(self):return list(self.info)
        def GetInfo(self,key):return self.info[key]

    class Prim:
        def __init__(self,path,backend):
            self.path=path;self.backend=backend;self.kind='';self.children=[]
            self.attributes=[];self.relationships=[];self.authored_properties=[]
            self.stack=[Spec(path)]
        def GetPath(self):return self.path
        def GetTypeName(self):return self.kind
        def GetAllChildren(self):return list(self.children)
        def GetChildren(self,prefetch=True):
            f.reads.append(('children',self.path,prefetch))
            if prefetch is not False:raise AssertionError('Fabric prefetch is forbidden')
            return list(self.children)
        def GetAttributes(self):return list(self.attributes)
        def GetRelationships(self):return list(self.relationships)
        def GetAuthoredProperties(self):return list(self.authored_properties)
        def GetPrimStack(self):return list(self.stack)

    class Fabric:
        def GetPrimAtPath(self,path,prefetch=True):
            f.reads.append(('prim',path,prefetch))
            if prefetch is not False:raise AssertionError('Fabric prefetch is forbidden')
            return f.rt.get(path)
        def RemovePrim(self,path):return remove('fabric',path,f.rt)

    def remove(backend,path,prims):
        f.removals.append((backend,path))
        if backend=='usd' and (not f.edit_targets or f.edit_targets[-1] is not session):
            raise AssertionError('Wrong edit target')
        if f.remove_fault==backend+'_exception':raise RuntimeError('removal failed')
        if f.remove_fault==backend+'_false':return False
        if f.remove_fault!=backend+'_retained':prims.pop(path,None)
        if backend=='usd':f.after_usd_remove()
        if f.remove_fault==backend+'_reappears':prims[path]=Prim(path,backend)
        return True

    @contextlib.contextmanager
    def edit(stage,layer):
        f.edits.append(layer);f.edit_targets.append(layer)
        try:yield
        finally:f.edit_targets.pop()

    original_view=f.api.View
    class View(original_view):
        def __init__(self,custom_base_path):
            super().__init__(custom_base_path)
            for backend,prims in (('usd',f.usd),('fabric',f.rt)):
                root=Prim(custom_base_path,backend);child=Prim(self.system_path,backend)
                root.children.append(child);prims[custom_base_path]=root;prims[self.system_path]=child
        def destroy(self):
            f.calls.append('destroy')
            if 'destroy' in f.failures:raise RuntimeError('public destroy failed')
            for prims in (f.usd,f.rt):
                prims.pop(self.system_path,None);prims[self.base].children.clear()

    f.fabric_stage=Fabric();f.Prim=Prim;f.api.View=View
    f.api.fabric_prim=lambda path:f.fabric_stage.GetPrimAtPath(path,False)
    f.api.fabric_remove=f.fabric_stage.RemovePrim
    f.api.Usd.EditContext=edit;f.api.Sdf=SimpleNamespace(SpecifierDef='def',SpecifierOver='over')
    f.stage.RemovePrim=lambda path:remove('usd',path,f.usd)
    return f


def executed_hmi():
    ui=ModuleType('omni.ui');omni=ModuleType('omni');omni.ui=ui
    spec=importlib.util.spec_from_file_location('llm_pda_simulator._warning_snapshot_test',ROOT/'extension/llm_pda.simulator/llm_pda_simulator/hmi.py')
    module=importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules,{'omni':omni,'omni.ui':ui}):spec.loader.exec_module(module)
    manager=module.HMIManager.__new__(module.HMIManager)
    visual=module.VisualTextModality.__new__(module.VisualTextModality)
    visual.window=SimpleNamespace(visible=False);visual.label=SimpleNamespace(text='');visual.hide_at_s=None
    manager.visual=visual;manager.last_warning={'message':'INTENDED NOT EXECUTED','presented':True};manager.history=[manager.last_warning]
    manager.audio=SimpleNamespace(clear=lambda:None);manager.tactile=SimpleNamespace(clear=lambda:None)
    return manager


class WarningViewTests(unittest.TestCase):
    def test_owned_empty_session_and_fabric_roots_removed_after_final_barrier(self):
        f=residual_fixture();root_before=f.stage.GetRootLayer().ExportToString();view=make_view(f)
        self.assertFalse(view.failed);path=view.namespace;system=view.system_path
        self.assertTrue(view.close());self.assertFalse(view.cleanup_complete)
        self.assertFalse(view.registered);self.assertIs(warning_view._claims[path],view)
        self.assertNotIn(system,f.usd);self.assertNotIn(system,f.rt)
        self.assertTrue(view.claimed);self.assertEqual(f.removals,[])
        self.assertFalse(view.finish_close(final=False));self.assertEqual(f.removals,[])
        self.assertTrue(view.finish_close());self.assertEqual(f.removals,[('usd',path),('fabric',path)])
        self.assertEqual(f.usd,{});self.assertEqual(f.rt,{})
        self.assertTrue(view.cleanup_complete);self.assertFalse(view.claimed)
        self.assertNotIn(path,warning_view._claims);self.assertFalse(view.failed)
        self.assertEqual(f.stage.GetRootLayer().ExportToString(),root_before)
        self.assertTrue(all(layer is f.session for layer in f.edits))
        # Either backend can already have retired its base independently.
        for absent in ('usd','fabric'):
            f=residual_fixture();view=make_view(f);path=view.namespace;view.close()
            (f.usd if absent=='usd' else f.rt).clear()
            self.assertTrue(view.finish_close())
            self.assertEqual(f.removals,[('fabric' if absent=='usd' else 'usd',path)])

    def test_owned_release_drops_vendor_refs_before_final_namespace_verification(self):
        f=residual_fixture();view=make_view(f);path=view.namespace
        refs=[weakref.ref(getattr(view,name)) for name in ('view','frame','widget','label')]
        f.frames.clear();f.widgets.clear();f.labels.clear()
        self.assertTrue(view.close());self.assertTrue(all(ref() is None for ref in refs))
        self.assertTrue(all(getattr(view,name) is None for name in ('view','frame','widget','label')))
        self.assertFalse(view.cleanup_complete);self.assertIs(view.stage,f.stage)
        self.assertIs(view.session_layer,f.session);self.assertIs(warning_view._claims[path],view)
        self.assertTrue(view.finish_close());self.assertNotIn(path,warning_view._claims)

    def test_cleanup_queries_never_prefetch_usd_into_fabric(self):
        f=residual_fixture()
        names=('omni','omni.ui','omni.ui.scene','omni.kit','omni.kit.scene_view',
               'omni.kit.scene_view.xr','pxr','usdrt')
        modules={name:ModuleType(name) for name in names}
        for name,module in modules.items():
            if '.' in name:setattr(modules[name.rsplit('.',1)[0]],name.rsplit('.',1)[1],module)
        modules['omni.ui'].__dict__.update(vars(f.api.ui))
        modules['omni.ui.scene'].__dict__.update(vars(f.api.sc))
        modules['omni.kit.scene_view.xr'].XRSceneView=f.api.View
        modules['omni.kit.scene_view.xr'].XRPrimPathTransformBasis=f.api.Basis
        modules['pxr'].Usd=f.api.Usd;modules['pxr'].Sdf=f.api.Sdf
        modules['usdrt'].Usd=SimpleNamespace(Stage=SimpleNamespace(Attach=lambda _:f.fabric_stage))
        modules['usdrt'].Sdf=SimpleNamespace(Path=lambda path:path)
        f.viewport.usd_context.get_stage_id=lambda:17
        with patch.dict(sys.modules,modules):f.api=warning_view.bindings(f.viewport)
        view=make_view(f);self.assertFalse(view.failed);self.assertTrue(view.close())
        self.assertTrue(view.finish_close());self.assertGreater(len(f.reads),8)
        self.assertTrue(any(kind=='children' for kind,_,_ in f.reads))
        self.assertTrue(all(prefetch is False for _,_,prefetch in f.reads))

    def test_residual_cleanup_rejects_any_property_child_or_system_resource(self):
        for backend in ('usd','fabric'):
            for defect in ('attribute','relationship','typed','inactive_child','system',
                           'authored_property','unknown_metadata','spec_child','spec_property','api_schema'):
                if backend=='fabric' and defect in ('authored_property','unknown_metadata','spec_child','spec_property'):
                    continue
                with self.subTest(backend=backend,defect=defect):
                    f=residual_fixture();view=make_view(f);path=view.namespace;view.close()
                    self.addCleanup(warning_view._claims.pop,path,None)
                    prims=f.usd if backend=='usd' else f.rt;prim=prims[path]
                    if defect=='attribute':prim.attributes.append('outside_five_drawable_names')
                    elif defect=='relationship':prim.relationships.append('foreign_target')
                    elif defect=='typed':prim.kind='Scope'
                    elif defect=='inactive_child':prim.children.append(SimpleNamespace(active=False))
                    elif defect=='system':prims[view.system_path]=f.Prim(view.system_path,backend)
                    elif defect=='authored_property':prim.authored_properties.append('hidden')
                    elif defect=='unknown_metadata':prim.stack[0].info['customData']={'unknown':'value'}
                    elif defect=='spec_child':prim.stack[0].nameChildren['inactive']=object()
                    elif defect=='spec_property':prim.stack[0].properties['hidden']=object()
                    elif defect=='api_schema':
                        if backend=='usd':prim.stack[0].info['apiSchemas']=['UnknownAPI']
                        else:prim.attributes.append('UnknownAPI')
                    self.assertFalse(view.finish_close());self.assertTrue(view.failed)
                    self.assertFalse(view.cleanup_complete);self.assertEqual(f.removals,[])
                    self.assertIs(warning_view._claims[path],view)

    def test_residual_cleanup_rejects_foreign_layer_stage_or_claim(self):
        for defect in ('stage','stage_member','session','absence_proof','foreign_layer',
                       'foreign_spec','claim','namespace','system_equals_root','missing_system',
                       'unknown_specifier','missing_specifier','typed_spec'):
            with self.subTest(defect=defect):
                f=residual_fixture();view=make_view(f);path=view.namespace;view.close()
                self.addCleanup(warning_view._claims.pop,path,None)
                if defect=='stage':f.current_stage[0]=object()
                elif defect=='stage_member':view.stage=SimpleNamespace(GetPrimAtPath=lambda _:None)
                elif defect=='session':f.current_session[0]=object()
                elif defect=='absence_proof':view._namespace_was_absent=False
                elif defect=='foreign_layer':f.usd[path].stack[0].layer=f.stage.GetRootLayer()
                elif defect=='foreign_spec':f.usd[path].stack.append(SimpleNamespace(layer=f.stage.GetRootLayer()))
                elif defect=='claim':warning_view._claims[path]=object()
                elif defect=='namespace':view.namespace=path+'_foreign'
                elif defect=='system_equals_root':view.system_path=path
                elif defect=='missing_system':view.system_path=None
                elif defect=='unknown_specifier':f.usd[path].stack[0].info['specifier']='class'
                elif defect=='missing_specifier':f.usd[path].stack[0].info.clear()
                elif defect=='typed_spec':f.usd[path].stack[0].info['typeName']='Xform'
                self.assertFalse(view.finish_close());self.assertTrue(view.failed)
                self.assertFalse(view.cleanup_complete);self.assertEqual(f.removals,[])
                self.assertIn(path,warning_view._claims);self.assertIn(path,f.usd);self.assertIn(path,f.rt)

    def test_partial_or_false_removal_keeps_quarantine_and_original_absence_requirement(self):
        faults=('usd_false','usd_exception','usd_retained','usd_reappears',
                'fabric_false','fabric_exception','fabric_retained','fabric_reappears',
                'fabric_dirtied','stage_replaced','fabric_read_error','usd_read_error')
        for fault in faults:
            with self.subTest(fault=fault):
                f=residual_fixture();view=make_view(f);path=view.namespace;view.close()
                self.addCleanup(warning_view._claims.pop,path,None);f.remove_fault=fault
                if fault=='fabric_dirtied':f.after_usd_remove=lambda:f.rt[path].attributes.append('late_resource')
                elif fault=='stage_replaced':f.after_usd_remove=lambda:f.current_stage.__setitem__(0,object())
                elif fault=='fabric_read_error':
                    f.api.fabric_prim=lambda _:(_ for _ in ()).throw(RuntimeError('unknown fabric'))
                elif fault=='usd_read_error':
                    f.stage.GetPrimAtPath=lambda _:(_ for _ in ()).throw(RuntimeError('unknown usd'))
                self.assertFalse(view.finish_close());self.assertTrue(view.failed)
                self.assertFalse(view.cleanup_complete);self.assertIs(warning_view._claims[path],view)
                before=list(f.removals);f.usd.clear();f.rt.clear()
                self.assertFalse(view.finish_close());self.assertEqual(f.removals,before)
                self.assertIs(warning_view._claims[path],view)

    def test_duplicate_close_and_finish_do_not_repeat_removal_or_touch_foreign_namespace(self):
        f=residual_fixture();foreign='/LLMPDA_XRWarning_foreign'
        for backend,prims in (('usd',f.usd),('fabric',f.rt)):
            prims[foreign]=f.Prim(foreign,backend);prims[foreign].attributes.append('foreign_data')
        paths=[]
        for _ in range(3):
            view=make_view(f);path=view.namespace;paths.append(path)
            self.assertTrue(view.close());self.assertTrue(view.close());self.assertEqual(len(f.removals),2*(len(paths)-1))
            self.assertTrue(view.finish_close());before=list(f.removals);calls=list(f.calls)
            for _ in range(3):self.assertTrue(view.close());self.assertTrue(view.finish_close())
            self.assertEqual(f.removals,before);self.assertEqual(f.calls,calls)
            self.assertEqual(set(f.usd),{foreign});self.assertEqual(set(f.rt),{foreign})
        self.assertEqual(len(set(paths)),3);self.assertEqual(f.calls.count('remove'),3)
        self.assertEqual(f.removals,[(backend,path) for path in paths for backend in ('usd','fabric')])

    def test_visual_presentation_reads_executed_window_not_last_warning(self):
        hmi=executed_hmi();self.assertEqual(hmi.visual_presentation(),{'visible':False,'text':''})
        hmi.visual.present('Exact <text> & Unicode Ω',3,4)
        self.assertEqual(hmi.visual_presentation(),{'visible':True,'text':'Exact <text> & Unicode Ω'})
        runtime=SimpleNamespace(_manager=SimpleNamespace(hmi=hmi),status=lambda:SimpleNamespace(closed=False))
        service=StudyService(runtime);self.assertEqual(service.visual_presentation(),hmi.visual_presentation())
        runtime.status=lambda:SimpleNamespace(closed=True);self.assertIsNone(service.visual_presentation())
        runtime._manager=None;self.assertIsNone(service.visual_presentation())

    def test_visual_presentation_clear_reset_and_teardown_are_fresh_copies(self):
        hmi=executed_hmi();hmi.visual.present('TAKE OVER NOW',3,4)
        first=hmi.visual_presentation();first['text']='foreign';first['visible']=False
        self.assertEqual(hmi.visual_presentation(),{'visible':True,'text':'TAKE OVER NOW'})
        hmi.update(6.999);self.assertTrue(hmi.visual_presentation()['visible'])
        hmi.update(7);self.assertFalse(hmi.visual_presentation()['visible'])
        hmi.visual.present('TAKE OVER NOW',8,4);hmi.clear_active_outputs();self.assertFalse(hmi.visual_presentation()['visible'])
        hmi.visual.present('TAKE OVER NOW',8,4);hmi.reset();self.assertFalse(hmi.visual_presentation()['visible'])
        hmi.visual.shutdown();self.assertIsNone(hmi.visual_presentation())

    def test_warning_view_mirrors_exact_text_visibility_without_clock_or_trial_command(self):
        f=view_fixture();view=make_view(f)
        try:
            self.assertFalse(view.failed);self.assertFalse(view.visible)
            for visible,text in [(True,'Exact <text> Ω'),(False,'Exact <text> Ω'),(True,'NEXT'),(False,'NEXT')]:
                f.value.update(visible=visible,text=text);view.update(f.service,f.stage,f.window,available=True)
                self.assertEqual(view.label.text,text);self.assertIs(view.widget.visible,visible)
            self.assertEqual(f.calls.count('construct'),1);self.assertEqual(f.calls.count('add'),1)
        finally:self.assertTrue(view.close())

    def test_warning_view_uses_camera_basis_units_and_bright_text_only(self):
        for units,position,scale in ((1,(0,-.10,-1.),.70/800),(.01,(0,-10.,-100.),.0875)):
            with self.subTest(meters_per_unit=units):
                f=view_fixture();view=make_view(f,units)
                try:
                    self.assertFalse(view.failed);self.assertEqual(f.transforms[0],{'basis':('basis','/camera')})
                    self.assertEqual(f.transforms[1],{'transform':('translation',position)})
                    self.assertEqual(f.transforms[2],{'transform':('scale',(scale,)*3)})
                    self.assertEqual(f.widgets[0].size,(800,160));self.assertEqual(len(f.labels),1)
                    self.assertEqual(f.labels[0].kwargs,{'alignment':'center','word_wrap':True,'style':{'color':0xff00ffff,'font_size':64}})
                    self.assertEqual(f.edits,['session']);self.assertEqual(f.stage.GetRootLayer().ExportToString(),'unchanged root')
                finally:view.close()

    def test_warning_view_rejects_oversize_source_and_foreign_namespace(self):
        for text in ('x'*513,'\ud800'):
            f=view_fixture();f.value['text']=text;view=make_view(f)
            self.assertTrue(view.failed);self.assertTrue(view.closed);self.assertNotIn('construct',f.calls)
        f=view_fixture();f.fabric.add('/LLMPDA_XRWarning_collision')
        with patch.object(warning_view,'uuid4',return_value=SimpleNamespace(hex='collision')):view=make_view(f)
        self.assertTrue(view.failed);self.assertEqual(f.calls,[]);self.assertEqual(f.fabric,{'/LLMPDA_XRWarning_collision'})
        f=view_fixture();view=make_view(f);f.value['text']='x'*513;view.update(f.service,f.stage,f.window,available=True)
        self.assertTrue(view.failed);self.assertFalse(view.visible);self.assertEqual(f.fabric,set())

    def test_warning_view_stage_service_viewport_loss_hides_and_releases_once(self):
        for loss in ('stage','service','window','source'):
            f=view_fixture();f.value['visible']=True;view=make_view(f)
            service,stage,window=f.service,f.stage,f.window
            if loss=='stage':stage=object()
            if loss=='service':service=object()
            if loss=='window':window=object()
            if loss=='source':f.service.visual_presentation=lambda:None
            view.update(service,stage,window,available=loss!='xr')
            self.assertTrue(view.closed);self.assertFalse(view.visible);self.assertTrue(view.cleanup_complete)
            before=list(f.calls);view.update(f.service,f.stage,f.window,available=True);view.close();self.assertEqual(f.calls,before)
        f=view_fixture();f.value['visible']=True;view=make_view(f)
        view.update(f.service,f.stage,f.window,available=False)
        self.assertFalse(view.visible);self.assertFalse(view.closed)
        view.update(f.service,f.stage,f.window,available=True)
        self.assertTrue(view.visible);self.assertEqual(f.calls.count('construct'),1);view.close()

    def test_warning_view_reenable_has_no_duplicate_frame_renderer_or_subscription(self):
        f=view_fixture();paths=set()
        for _ in range(3):
            view=make_view(f);self.assertFalse(view.failed);paths.add(view.namespace)
            for _ in range(3):view.update(f.service,f.stage,f.window,available=True)
            self.assertTrue(view.close());self.assertEqual(f.fabric,set());self.assertNotIn(view.namespace,warning_view._claims)
        self.assertEqual(len(paths),3);self.assertEqual(f.calls.count('construct'),3);self.assertEqual(f.calls.count('remove'),3)

    def test_warning_view_shutdown_attempts_all_release_steps_on_failure(self):
        for failed in ('scene.clear','destroy','frame.clear','remove'):
            f=view_fixture();view=make_view(f);f.failures.add(failed);self.assertFalse(view.close())
            self.assertEqual(f.calls[-4:],['scene.clear','destroy','frame.clear','remove'])
            self.assertTrue(view.failed);self.assertIs(warning_view._claims[view.namespace],view)
            before=list(f.calls);self.assertFalse(view.close());self.assertEqual(f.calls,before)
            # Isolate fault-injected test claims; production has no force-clear path.
            warning_view._claims.pop(view.namespace)
        f=view_fixture();f.failures.add('add');view=make_view(f)
        self.assertTrue(view.failed);self.assertIn('remove',f.calls);self.assertTrue(view.cleanup_complete)
        f=view_fixture();view=make_view(f);view.view.destroy=lambda:f.calls.append('destroy')
        self.assertTrue(view.close());self.assertFalse(view.failed);self.assertFalse(view.cleanup_complete)
        f.fabric.clear()  # Public render barrier has completed deferred removal.
        self.assertTrue(view.finish_close());self.assertNotIn(view.namespace,warning_view._claims)


if __name__=='__main__':unittest.main()
