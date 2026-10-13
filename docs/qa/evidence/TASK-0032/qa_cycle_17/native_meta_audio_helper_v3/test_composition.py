"""Focused QA-driver fixtures. No native/API success claimed by these checks."""
import ast,asyncio,math,unittest
from pathlib import Path
from types import SimpleNamespace as NS
T=ast.parse(Path(__file__).with_name('native_audio.py').read_text())
def load(node,scope):
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'QA-driver-fixture','exec'),scope)

class Composition(unittest.TestCase):
    def test_camera_and_context_contract(self):
        prim=NS(IsValid=lambda:True,IsActive=lambda:True,IsDefined=lambda:True,IsA=lambda kind:True,
                GetParent=lambda:NS(GetPath=lambda:'/ego'))
        stage=NS(GetPrimAtPath=lambda _:prim);window=NS(viewport_api=NS(usd_context=NS(get_stage=lambda:stage)))
        scope={'math':math,'UsdGeom':NS(Camera=object())}
        load(next(n for n in T.body if isinstance(n,ast.FunctionDef) and n.name=='camera_contract'),scope)
        fn=scope['camera_contract'];roles={'ego.camera':'/ego/camera','ego':'/ego'}
        self.assertTrue(fn(stage,window,'/ego/camera',roles,.01))
        for camera,unit in (('/other',.01),('/ego/camera',0),('/ego/camera',float('nan'))):
            self.assertFalse(fn(stage,window,camera,roles,unit))
        window.viewport_api.usd_context.get_stage=lambda:object()
        self.assertFalse(fn(stage,window,'/ego/camera',roles,.01))
    def callback(self,view):
        calls={'calls':0,'failed':False,'error_name':None};service=object();stage=object();window=object()
        scope={'warning_callback':calls,'warning_view':view,'service':service,'context':NS(get_stage=lambda:stage),
               'get_active_viewport_window':lambda:window,'xr_ready':lambda _:True,'xr_observation':lambda *_:None,'meta':None,'core':None}
        node=next(n for n in ast.walk(T) if isinstance(n,ast.FunctionDef) and n.name=='reflect_warning');load(node,scope)
        return scope['reflect_warning'],calls
    def test_reflection_only_and_latched_error(self):
        seen=[];view=NS(update=lambda *a,**k:seen.append((a,k)),status=lambda:{'failed':False})
        callback,calls=self.callback(view);callback(None)
        self.assertEqual(calls['calls'],1);self.assertEqual(len(seen),1);self.assertEqual(seen[0][1],{'available':True})
        view.update=lambda *a,**k:(_ for _ in ()).throw(ValueError('fixture'))
        callback(None);callback(None)
        self.assertTrue(calls['failed']);self.assertEqual(calls['calls'],2);self.assertEqual(calls['error_name'],'ValueError')
    def test_public_shutdown_status_precedes_disable(self):
        source=Path(__file__).with_name('native_audio.py').read_text()
        begin=source.index('            if meta is not None:\n                # Public lifecycle')
        end=source.index('        except Exception:',begin)
        import textwrap
        fragment=textwrap.dedent(source[begin:end]);events=[];active=[object()]
        class Meta:
            dead=False
            def on_shutdown(self):events.append('shutdown');active[0]=None
            def get_status(self):
                if self.dead:raise AssertionError('stale access')
                events.append('status');return dict(subscription_count=0,shutdown=True,cleanup_error=None)
        meta=Meta()
        def disable(*args):events.append('disable');meta.dead=True
        async def update():pass
        def check(name,ok,*args):self.assertTrue(ok,name)
        scope=dict(meta=meta,manager=NS(set_extension_enabled_immediate=disable,is_extension_enabled=lambda _:False),
                   APP=NS(next_update_async=update),asyncio=asyncio,check=check,get_active_instance=lambda:active[0],
                   core=NS(is_xr_enabled=lambda:False,is_xr_display_enabled=lambda:False))
        exec('async def cleanup():\n'+textwrap.indent(fragment,'    '),scope)
        asyncio.run(scope['cleanup']());self.assertEqual(events,['shutdown','status','disable'])
    def test_single_subscription_and_release_before_stop(self):
        source=Path(__file__).with_name('native_audio.py').read_text()
        self.assertEqual(source.count('create_subscription_to_pop('),1)
        self.assertLess(source.index('warning_subscription.unsubscribe()'),source.index("pending = meta.stop_viewing"))
        self.assertLess(source.index('warning_view.close()'),source.index("pending = meta.stop_viewing"))
        self.assertLess(source.index("await barrier('warning_release')"),source.index('warning_view.finish_close()'))

if __name__=='__main__':unittest.main(verbosity=2)
