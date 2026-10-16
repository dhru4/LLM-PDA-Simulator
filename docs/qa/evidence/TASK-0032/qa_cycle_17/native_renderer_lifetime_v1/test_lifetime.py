import ast,unittest,weakref
from pathlib import Path
from types import SimpleNamespace as NS
from lifetime import OwnedControl,Budget,query_bool,absent

class LifetimeTests(unittest.TestCase):
    def fixture(self,fail=None):
        log=[]
        def call(name):
            log.append(name)
            if fail==name:raise RuntimeError('fixture')
        class View:
            def __init__(self):self.scene=NS(clear=lambda:call('clear'))
            def destroy(self):call('destroy')
        class Frame:
            def clear(self):call('frame')
        c=OwnedControl();c.view=View();c.frame=Frame();c.label=Frame();c.widget=Frame()
        c.viewport=NS(remove_scene_view=lambda v:call('remove'));c.registered=True;c.track()
        return c,log
    def test_held_then_dropped_weak_reference_no_forced_gc(self):
        c,log=self.fixture();c.release_once();self.assertTrue(c.alive());c.drop();self.assertFalse(c.alive())
        self.assertEqual(log,['clear','destroy','frame','remove'])
    def test_release_once_and_all_operations_after_failure(self):
        for error in ('clear','destroy','frame','remove'):
            c,log=self.fixture(error);c.release_once();c.release_once()
            self.assertEqual(log,['clear','destroy','frame','remove']);self.assertEqual(sum(not x['success'] for x in c.operations),1)
            c.drop();self.assertFalse(c.alive())
    def test_drop_before_release_rejected(self):
        c,_=self.fixture()
        with self.assertRaises(RuntimeError):c.drop()
    def test_independent_public_query_error_not_absence(self):
        def fail():raise ValueError('private detail must not be emitted')
        value=query_bool(fail);self.assertEqual(value,{'present':None,'error_name':'ValueError'})
        self.assertFalse(absent({'usd':value,'fabric':query_bool(lambda:False),'weak_view_alive':False}))
    def test_absence_requires_both_namespaces_and_dead_wrapper(self):
        row={'usd':query_bool(lambda:False),'fabric':query_bool(lambda:False),'weak_view_alive':False}
        self.assertTrue(absent(row))
        for key in ('usd','fabric','weak_view_alive'):
            altered=dict(row);altered[key]=True if key=='weak_view_alive' else query_bool(lambda:True)
            self.assertFalse(absent(altered))
    def test_shared_budget_counts_held_and_dropped(self):
        now=[0];b=Budget(lambda:now[0]);[b.admit_update() for _ in range(300)]
        with self.assertRaises(TimeoutError):b.admit_update()
        b=Budget(lambda:now[0]);now[0]=30
        with self.assertRaises(TimeoutError):b.admit_update()
    def test_frozen_driver_prohibits_scientific_commands_private_mutation_gc(self):
        tree=ast.parse(Path(__file__).with_name('native_lifetime.py').read_text())
        calls=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        for forbidden in ('prepare_trial','prepare_warning','run','reset_trial','abort_trial','clear_hmi','PlaySound','collect'):
            self.assertNotIn(forbidden,calls)
        source=Path(__file__).with_name('native_lifetime.py').read_text()
        for forbidden in ('_claims','WarningView(','.finish_close(','.stop()','create_subscription_to_pop'):
            self.assertNotIn(forbidden,source)
        self.assertEqual(source.count('XRSceneView(custom_base_path='),1)
        self.assertLess(source.index("snapshot('HELD_AFTER_BARRIER'"),source.index('control.drop()'))
        self.assertLess(source.index('meta.on_shutdown()'),source.index("manager.set_extension_enabled_immediate('llmpda.xr.meta_simulator',False)"))

if __name__=='__main__':unittest.main(verbosity=2)
