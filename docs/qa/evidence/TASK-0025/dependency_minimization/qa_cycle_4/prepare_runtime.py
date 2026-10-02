from pathlib import Path
import difflib,json
ROOT=Path.cwd();OUT=ROOT/'docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4';OLD=ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3'
source=(OLD/'foundation_observer_probe.py').read_text(encoding='utf-8-sig')
modified=source.replace("XR_NAMES=['omni.kit.xr.core','omni.kit.xr.ui.window.profile','omni.kit.xr.ui.window.viewport','omni.kit.xr.ui.stage','omni.kit.xr.cloudxr']","XR_NAMES=['omni.kit.xr.core','omni.kit.xr.system.openxr','omni.kit.xr.cloudxr']")
modified=modified.replace("check('all_five_genuine_xr_enabled'","check('all_three_minimal_genuine_xr_enabled'")
start=modified.index('XR_EXPECTED=');end=modified.index('VENDOR_SOURCE_SETTINGS=')
modified=modified[:start]+'''XR_EXPECTED={"omni.kit.xr.core":"109.0.0","omni.kit.xr.cloudxr":"6.0.7","omni.kit.xr.system.openxr":"109.0.0"}
OMITTED=['omni.kit.xr.ui.window.profile','omni.kit.xr.ui.window.viewport','omni.kit.xr.ui.stage','omni.kit.scene_view.xr','omni.kit.scene_view.xr_utils','omni.kit.xr.system.simulatedxr']
'''+modified[end:]
start=modified.index("    if MODE=='xr':",modified.index('def registration_snapshot'));end=modified.index('    STABLE_SAMPLES.append(value)',start)
modified=modified[:start]+'''    value['omitted_package_enabled_ids']={n:manager.get_enabled_extension_id(n) for n in OMITTED}
    check('omitted_UI_sceneview_simulated_packages_disabled_'+label,not any(value['omitted_package_enabled_ids'].values()),value['omitted_package_enabled_ids'])
    if MODE=='xr':
        check('exact_genuine_minimal_xr_versions_'+label,len(selected)==3 and all('.'.join(str(x) for x in selected[n]['version'][:3])==version for n,version in XR_EXPECTED.items()),selected)
        check('one_existing_core_owner_no_UI_owners_'+label,len(owners)==1 and owners[0]['class'].endswith('.XRCoreExtension'),owners)
        check('single_core_component_registration_set_'+label,owners[0]['fields'].get('_XRCoreExtension__components',{}).get('count') in (4,5),owners)
        from omni.kit.xr.system.openxr import get_available_runtime_services,get_instance_handle,get_session_handle
        services=plain(get_available_runtime_services())
        value['available_runtime_services']=services
        check('CloudXR_runtime_registered_'+label,isinstance(services,list) and sum(s.get('type')=='cloudxr' for s in services)==1,services)
        value['openxr_instance_handle']=get_instance_handle();value['openxr_session_handle']=get_session_handle()
        check('OpenXR_no_active_instance_or_session_'+label,value['openxr_instance_handle']==0 and value['openxr_session_handle']==0,{'instance':value['openxr_instance_handle'],'session':value['openxr_session_handle']})
    else:
        check('desktop_no_XR_python_owners_'+label,not owners,owners)
    if MODE=='desktop':
        desktop_graph=json.loads((OUT/'extension_graph_and_settings.json').read_text())
    else:
        graph_paths=list((OUT.parent.parent/'desktop_before').glob('*/extension_graph_and_settings.json'))
        check('one_fresh_cycle4_desktop_reference_'+label,len(graph_paths)==1,[str(p) for p in graph_paths])
        desktop_graph=json.loads(graph_paths[0].read_text())
    desktop=desktop_graph['protected_base_settings']
    desktop_enabled={e['name']:e for e in desktop_graph['installed_extensions'] if e['enabled']}
    check('desktop_reference_205_packages_'+label,len(desktop_enabled)==205,len(desktop_enabled))
    actual_enabled={e['name']:e for e in exts if e['enabled']}
    def selection(e):return {'id':e['id'],'package_id':e['package_id'],'path':str(Path(e['path']).resolve()).lower()}
    package_comparison={n:{'desktop':selection(e),'actual':selection(actual_enabled[n]) if n in actual_enabled else None} for n,e in desktop_enabled.items()}
    drift={n:v for n,v in package_comparison.items() if v['desktop']!=v['actual']}
    value['desktop_205_actual_selection_comparison']=package_comparison
    check('all_205_desktop_package_ID_paths_preserved_'+label,not drift,drift)
    locks=BASE['settings']['app']['exts']['enabled']
    lock_values={lock:{'actual_id':actual_enabled.get(lock.rsplit('-',1)[0],{}).get('id'),'actual_selection':selection(actual_enabled[lock.rsplit('-',1)[0]]) if lock.rsplit('-',1)[0] in actual_enabled else None} for lock in locks}
    value['locked_26_selection_comparison']=lock_values
    check('all_26_current_locked_selections_preserved_'+label,len(locks)==26 and all(v['actual_id']==lock for lock,v in lock_values.items()),lock_values)
    import carb.tokens
    tokens=carb.tokens.get_tokens_interface()
    raw_font=protected['/app/font/file'];desktop_font=desktop['/app/font/file']
    resolved_font=tokens.resolve(raw_font);resolved_desktop_font=tokens.resolve(desktop_font)
    check('real_token_resolution_readable_'+label,isinstance(resolved_font,str) and isinstance(resolved_desktop_font,str) and '${' not in resolved_font and '${' not in resolved_desktop_font,{'raw':raw_font,'resolved':resolved_font,'desktop_raw':desktop_font,'desktop_resolved':resolved_desktop_font})
    font_path=Path(resolved_font).resolve();desktop_font_path=Path(resolved_desktop_font).resolve()
    check('resolved_font_files_exist_'+label,font_path.is_file() and desktop_font_path.is_file(),{'actual':str(font_path),'desktop':str(desktop_font_path)})
    value['font_comparison']={'raw_actual':raw_font,'raw_desktop':desktop_font,'resolved_actual':str(font_path),'resolved_desktop':str(desktop_font_path),'actual_file_sha256':hashlib.sha256(font_path.read_bytes()).hexdigest(),'desktop_file_sha256':hashlib.sha256(desktop_font_path.read_bytes()).hexdigest(),'loaded_font_face_not_asserted':True}
    check('resolved_font_path_and_bytes_equal_'+label,str(font_path).lower()==str(desktop_font_path).lower() and value['font_comparison']['actual_file_sha256']==value['font_comparison']['desktop_file_sha256'],value['font_comparison'])
    differences={p:{'desktop':desktop.get(p),'observed':protected.get(p)} for p in protected if desktop.get(p)!=protected.get(p)}
    value['protected_raw_differences_from_desktop']=differences
    value['raw_enabled_arrays']={'desktop':desktop['/app/exts/enabled'],'actual':protected['/app/exts/enabled']}
    value['future_lock_enforcement_not_asserted']=True
    semantic_differences={p:v for p,v in differences.items() if p not in ('/app/font/file','/app/exts/enabled')}
    check('exact_base_environment_name_'+label,protected['/app/environment/name']==desktop['/app/environment/name']=='LLM PDA Simualator',protected['/app/environment/name'])
    check('all_other_protected_settings_equal_'+label,set(semantic_differences)<=({'/app/window/title'} if MODE=='xr' else set()),semantic_differences)
    if MODE=='xr':check('approved_XR_window_title_'+label,protected['/app/window/title']=='LLM-PDA Simulator XR',protected['/app/window/title'])
'''+modified[end:]
(OUT/'foundation_observer_probe.py').write_text(modified,encoding='utf-8')
(OUT/'observer_delta_from_cycle3.diff').write_text(''.join(difflib.unified_diff(source.splitlines(True),modified.splitlines(True),fromfile='cycle3/foundation_observer_probe.py',tofile='cycle4/foundation_observer_probe.py')),encoding='utf-8')
(OUT/'run_foundation_smoke.ps1').write_bytes((OLD/'run_foundation_smoke.ps1').read_bytes())
evaluator=(OLD/'exception_evaluator.py').read_text().replace("APPROVAL=HERE.parent/'owner_approved_baseline_exception/owner_approval.json'","APPROVAL=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0025/environment_resumption/owner_approved_baseline_exception/owner_approval.json')")
(OUT/'exception_evaluator.py').write_text(evaluator,encoding='utf-8')
runner=(OLD/'run_smoke.py').read_text().replace("HERE.parent/'implementation/20261002T193454Z/after_inventory.json'","ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/implementation/20261002T193454Z/after_inventory.json'").replace("HERE.parent/'owner_approved_baseline_exception/owner_approval.json'","ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/owner_approved_baseline_exception/owner_approval.json'")
runner=runner.replace("ROOT/'dist/llm_pda.simulator-0.8.0.zip'","ROOT/'dist/llm_pda.simulator-0.8.0.zip',KIT/'kit/resources/fonts/OpenSans-SemiBold.ttf'")
runner=runner.replace("p.name.startswith(('omni.kit.xr.','omni.kit.dev.utilities.bundle-','omni.kit.debug.python-'))","p.name.startswith(('omni.kit.xr.','omni.kit.scene_view.xr','omni.kit.dev.utilities.bundle-','omni.kit.debug.python-'))")
runner=runner.replace("'existing_vendor_registration_owners']:","'existing_vendor_registration_owners','desktop_205_actual_selection_comparison','locked_26_selection_comparison','font_comparison','omitted_package_enabled_ids']:")
(OUT/'run_smoke.py').write_text(runner,encoding='utf-8')
(OUT/'runner_delta_from_cycle3.diff').write_text(''.join(difflib.unified_diff((OLD/'run_smoke.py').read_text().splitlines(True),runner.splitlines(True),fromfile='cycle3/run_smoke.py',tofile='cycle4/run_smoke.py')),encoding='utf-8')
(OUT/'evaluator_location_only_delta.diff').write_text(''.join(difflib.unified_diff((OLD/'exception_evaluator.py').read_text().splitlines(True),evaluator.splitlines(True),fromfile='cycle3/exception_evaluator.py',tofile='cycle4/exception_evaluator.py')),encoding='utf-8')
compile(modified,str(OUT/'foundation_observer_probe.py'),'exec')
print('Minimal graph/type-guard/core-only owner/font tokens/205package+26lock semantic probe prepared; strict gates unchanged')
