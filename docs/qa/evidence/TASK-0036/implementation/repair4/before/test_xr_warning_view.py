import contextlib
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace, ModuleType
import unittest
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
    api=SimpleNamespace(View=View,Basis=lambda path:('basis',path),fabric_exists=lambda path:path in fabric,
        Usd=SimpleNamespace(EditContext=edit),ui=SimpleNamespace(Label=Label,Alignment=SimpleNamespace(CENTER='center')),
        sc=SimpleNamespace(Widget=Widget,Transform=transform,Matrix44=SimpleNamespace(
            get_translation_matrix=lambda *v:('translation',v),get_scale_matrix=lambda *v:('scale',v))))
    return SimpleNamespace(stage=stage,service=service,window=window,viewport=viewport,value=value,api=api,calls=calls,
                           fabric=fabric,failures=failures,transforms=transforms,labels=labels,widgets=widgets,frames=frames,edits=edits)


def make_view(fixture,units=1):return WarningView(fixture.service,fixture.stage,fixture.window,'/camera',units,api=fixture.api)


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
