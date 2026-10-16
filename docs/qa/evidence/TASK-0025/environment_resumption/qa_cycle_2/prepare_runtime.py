from pathlib import Path
import difflib,json
ROOT=Path.cwd();OUT=ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_2';OLD=OUT.parent/'qa_cycle_1'
wrapper=(OLD/'run_foundation_smoke.ps1').read_text(encoding='utf-8-sig')
(OUT/'run_foundation_smoke.ps1').write_text(wrapper,encoding='utf-8')
source=(OLD/'foundation_observer_probe.py').read_text(encoding='utf-8-sig')
added='''
# Cycle 2 read-only actual-registration/default snapshots; no vendor monkeypatching.
import gc
STABLE_SAMPLES=[]
XR_EXPECTED={"omni.kit.xr.core":"109.0.0","omni.kit.xr.ui.window.profile":"109.0.0","omni.kit.xr.ui.window.viewport":"109.0.0","omni.kit.xr.ui.stage":"109.0.0","omni.kit.xr.cloudxr":"6.0.7","omni.kit.xr.system.openxr":"109.0.0","omni.kit.xr.system.simulatedxr":"109.0.0"}
VENDOR_SOURCE_SETTINGS={}
for package in Path('D:/ov/kit-app-template/_build/windows-x86_64/release/extscache').glob('omni.kit.xr.*/config/extension.toml'):
    parsed=tomllib.loads(package.read_text(encoding='utf-8'))
    VENDOR_SOURCE_SETTINGS[package.parent.parent.name]=flatten(parsed.get('settings',{}))
def registration_snapshot(label):
    exts=list(manager.get_extensions());names={e['name']:e for e in exts}
    selected={n:{'id':names[n]['id'],'enabled':names[n]['enabled'],'path':names[n]['path'],'version':names[n]['version']} for n in XR_EXPECTED if n in names and names[n]['enabled']}
    protected={p:plain(settings.get(p)) for p in PROTECTED}
    classes={};owners=[]
    # Only observe existing GC-tracked Python objects; store strings/counts, never references.
    for obj in gc.get_objects():
        typ=type(obj);module=typ.__module__;name=typ.__name__
        if module.startswith('omni.kit.xr.'):
            key=module+'.'+name;classes[key]=classes.get(key,0)+1
            if name in ('XRCoreExtension','XRUIStageCommonExtension','XRUIProfileWindowExtension','XRUIViewportWindowExtension'):
                fields={}
                for k,v in getattr(obj,'__dict__',{}).items():
                    if any(s in k.lower() for s in ('sub','components','tools','gui_layers')):
                        if isinstance(v,(list,tuple,dict)):fields[k]={'count':len(v),'types':[type(x).__name__ for x in (v.values() if isinstance(v,dict) else v)]}
                        else:fields[k]={'present':v is not None,'type':type(v).__name__}
                owners.append({'class':key,'fields':fields})
    value={'label':label,'enabled_xr_graph':selected,'protected_base_settings':protected,'existing_vendor_python_class_counts':classes,'existing_vendor_registration_owners':owners,'vendor_declared_setting_values':{pkg:{p:plain(settings.get(p)) for p in paths} for pkg,paths in VENDOR_SOURCE_SETTINGS.items()},'native_registration_observation_limit':'No native callback/handler cardinality API was used; native internals are not asserted.'}
    if MODE=='xr':
        check('exact_genuine_xr_versions_'+label,len(selected)==7 and all('.'.join(str(x) for x in selected[n]['version'][:3])==version for n,version in XR_EXPECTED.items()),selected)
        check('one_existing_vendor_extension_owner_each_'+label,len(owners)==4 and len({o['class'] for o in owners})==4,owners)
        core_owners=[o for o in owners if o['class'].endswith('.XRCoreExtension')]
        stage_owners=[o for o in owners if o['class'].endswith('.XRUIStageCommonExtension')]
        check('single_core_component_registration_set_'+label,core_owners[0]['fields'].get('_XRCoreExtension__components',{}).get('count') in (4,5),core_owners)
        check('single_stage_tool_and_gui_set_'+label,stage_owners[0]['fields'].get('_XRUIStageCommonExtension__tools',{}).get('count')==6 and stage_owners[0]['fields'].get('_XRUIStageCommonExtension__gui_layers',{}).get('count')==3,stage_owners)
    desktop=json.loads((ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/desktop_before/20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0/extension_graph_and_settings.json').read_text())['protected_base_settings']
    differences={p:{'desktop':desktop.get(p),'observed':protected.get(p)} for p in protected if desktop.get(p)!=protected.get(p)}
    value['protected_differences_from_desktop']=differences
    check('no_unapproved_protected_base_override_'+label,set(differences)<=({'/app/window/title'} if MODE=='xr' else set()),differences)
    STABLE_SAMPLES.append(value);write('stable_registration_samples.json',STABLE_SAMPLES)
    xr_state(label)
orig_updates=namespace['_updates']
async def observed_updates(app_arg,count):
    await orig_updates(app_arg,count)
    # First late-stage snapshots follow successful reset, on distinct update turns.
    if any(c['name']=='camera_local_transform_preserved_reset' and c['passed'] for c in STATE['checks']) and len(STABLE_SAMPLES)<3:
        for _ in range(3):
            await orig_updates(app_arg,1)
            registration_snapshot('stable_frame_'+str(len(STABLE_SAMPLES)+1))
namespace['_updates']=observed_updates
'''
source=source.replace('async def run():',added+'\nasync def run():')
(OUT/'foundation_observer_probe.py').write_text(source,encoding='utf-8')
(OUT/'observer_delta_from_cycle1.diff').write_text(''.join(difflib.unified_diff((OLD/'foundation_observer_probe.py').read_text().splitlines(True),source.splitlines(True),fromfile='cycle1/foundation_observer_probe.py',tofile='cycle2/foundation_observer_probe.py')),encoding='utf-8')
(OUT/'wrapper_delta_from_cycle1.diff').write_text('',encoding='utf-8')
print('Cycle2 wrapper gates unchanged; additional read-only runtime graph/settings/registration/frame observations added')

