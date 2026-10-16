from pathlib import Path
import json,hashlib
N=Path(__file__).resolve().parent; old=N/'native_meta_audio_helper_v2'; new=N/'native_meta_audio_helper_v3';new.mkdir(exist_ok=False)
t=(old/'native_audio.py').read_text()
t=t.replace('from omni.kit.xr.core import XRCore','from omni.kit.xr.core import XRCore, XRPoseValidityFlags')
t=t.replace("and type(value['head_validity']) is int and value['head_validity'] & 3 == 3", "and isinstance(value['head_validity'], (int, XRPoseValidityFlags))\n            and not isinstance(value['head_validity'], bool) and value['head_validity'] >= 0\n            and value['head_validity'] & 3 == 3")
t=t.replace("'session_handle': handle, 'head_validity': flags, 'adapter': meta.get_status()}", "'session_handle': handle, 'head_validity': flags,\n            'head_validity_type': type(flags).__module__ + '.' + type(flags).__qualname__,\n            'adapter': meta.get_status()}")
start=t.index("            manager.set_extension_enabled_immediate('llmpda.xr.meta_simulator', False)")
end=t.index('        except Exception:',start)
t=t[:start]+'''            if meta is not None:
                # Public lifecycle callback while the managed object is still live.
                # Kit clears its __dict__ after managed disable; never read it then.
                meta.on_shutdown()
                status = meta.get_status()
                check('public_meta_observers_released', status['subscription_count'] == 0
                      and status['shutdown'] and status['cleanup_error'] is None, status)
                check('public_meta_owner_released_before_disable', get_active_instance() is None)
            manager.set_extension_enabled_immediate('llmpda.xr.meta_simulator', False)
            await asyncio.wait_for(APP.next_update_async(), 10)
            check('managed_meta_disabled', not manager.is_extension_enabled('llmpda.xr.meta_simulator'))
            check('public_meta_owner_released', get_active_instance() is None)
            check('xr_inactive_after_disable', not core.is_xr_enabled() and not core.is_xr_display_enabled())
'''+t[end:]
(new/'native_audio.py').write_text(t)
(new/'supervisor.py').write_bytes((old/'supervisor.py').read_bytes())
r=json.loads((old/'recipe.json').read_text());r.update(schema='task32_native_meta_audio_recipe_v3_preparation',status='DRAFT_ROOT_REVIEW_REQUIRED_NO_EXECUTION',preparation_scope='QA IntFlag/lifecycle correction only; await Research native Task7 text batch design and fresh profile admission')
(new/'recipe.json').write_text(json.dumps(r,indent=2)+'\n')
p=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kernel/py/omni/ext/_impl/_internal.py')
d={'source':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'lines':[260,261,266,267],'observed_public_lifetime':'Kit calls on_shutdown then explicitly clears extension __dict__. Old managed object get_status afterward is invalid QA observation. This additive proof postdates sealed attempt; no private API invocation.','prior_seal':'02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f'}
(new/'lifetime_proof.json').write_text(json.dumps(d,indent=2)+'\n')
print(new)
