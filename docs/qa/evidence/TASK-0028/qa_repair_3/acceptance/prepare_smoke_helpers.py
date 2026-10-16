"""Evidence-local copies of corrected probe; no native imports or launch."""
from pathlib import Path
import ast,json,difflib
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'qa_repair_2/kit1103_acceptance'
probe=(OLD/'desktop_smoke_probe_compare_corrected.py').read_text()
probe=probe.replace('import carb.settings','import carb.settings\nimport carb.tokens')
probe=probe.replace("'has_authored_value':iso.HasAuthoredValueOpinion()}","'has_authored_value':iso.HasAuthoredValueOpinion(),\n+           'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(iso.GetPath())) is not None]}")
probe=probe.replace("identity['kit_hash']=='00c488ae'", "identity['kit_version']=='110.3.0+feature.371399.00c488ae.gl' and identity['kit_hash']=='00c488ae'")
probe=probe.replace("for name in ('omni.physx','omni.physx.stageupdate'", "for name in ('omni.physx','omni.physx.vehicle','omni.physx.stageupdate'")
needle="        packages={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']}"
extra='''
        tokens=carb.tokens.get_tokens_interface()
        profile={name:tokens.resolve('${'+name+'}') for name in ('data','cache','config','app','app_documents','app_program_data','kit','root')}
        profile['settings']={key:{'value':SETTINGS.get(key),'type':type(SETTINGS.get(key)).__name__} for key in ('/app/userConfigPath','/app/settings/persistent','/app/settings/loadUserConfig','/app/settings/saveUserConfig','/app/hydra/renderSettings/saveUsdAttributes','/rtx/ecoMode/enabled')}
        STATE['profile']=profile;save()
        portable=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103')
        check('actual_portable_data_path',Path(profile['data']).resolve().is_relative_to(portable.resolve()),profile)
        check('desktop_routing_default_true',identity['saveUsdAttributes'] is True,identity['saveUsdAttributes'])
        graph=[]
        for package in provenance['resolved_packages']:
            name=package['id'].split('-',1)[0];enabled_id=manager.get_enabled_extension_id(name)
            if not enabled_id:continue
            native_dict=manager.get_extension_dict(enabled_id);actual_id=native_dict['package/packageId'] if native_dict else None
            path=manager.get_extension_path(enabled_id)
            graph.append({'name':name,'enabled_id':enabled_id,'package_id':actual_id,'path':path,'matches':actual_id==package['id'] and Path(path).resolve()==Path(package['target']).resolve()})
        STATE['enabled_graph']=graph;check('actual_enabled_package_graph_matches',all(row['matches'] for row in graph),graph)
'''
probe=probe.replace(needle,needle+extra)
(HERE/'desktop_smoke_probe.py').write_text(probe)
wrapper=(OLD/'run_desktop_smoke.py').read_text()
wrapper=wrapper.replace('def main():','''def shared_profiles():
    authority=json.loads((ROOT/'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a3/before.json').read_text())
    rows=[]
    for prior in authority['profiles']:
        path=Path(prior['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        rows.append({'path':str(path),'exists':path.exists(),'sha256':actual,'expected':prior['sha256'],'matches':path.exists()==prior['exists'] and actual==prior['sha256']})
    assert all(row['matches'] for row in rows),rows
    return rows

def main():''')
wrapper=wrapper.replace("    env=os.environ.copy()  # unchanged parent environment; no render/Hub/Eco override", """    shared_before=shared_profiles();write(out/'shared_profiles_before.json',shared_before)
    parent_env=os.environ.copy()
    env=launcher.build_child_environment(parent_env)
    assert os.environ.copy()==parent_env and env['OMNICLIENT_HUB_MODE']=='disabled'
    profile=launcher.prepare_profile()  # actual launch boundary, never dry-run
    write(out/'profile_admission.json',{'path':str(profile),'marker_sha256':hashlib.sha256((profile/launcher.PROFILE_MARKER).read_bytes()).hexdigest(),'marker':json.loads((profile/launcher.PROFILE_MARKER).read_text()),'parent_unchanged':os.environ.copy()==parent_env})""")
wrapper=wrapper.replace("'environment_overrides':{}", "'environment_overrides':{'OMNICLIENT_HUB_MODE':'disabled'}")
wrapper=wrapper.replace("'parent_relevant_env':{k:env.get(k)","'parent_relevant_env':{k:parent_env.get(k)")
wrapper=wrapper.replace("        rows=inventory();write(out/'processes_after.json',rows)","""        rows=inventory();write(out/'processes_after.json',rows)
        write(out/'shared_profiles_after.json',shared_profiles())""")
(HERE/'run_desktop_smoke.py').write_text(wrapper)
for name,new in [('desktop_smoke_probe.py',probe),('run_desktop_smoke.py',wrapper)]:
    ast.parse(new)
    original=(OLD/('desktop_smoke_probe_compare_corrected.py' if name.startswith('desktop_smoke_probe') else name)).read_text()
    (HERE/(name+'.diff')).write_text(''.join(difflib.unified_diff(original.splitlines(True),new.splitlines(True),fromfile='preserved/'+name,tofile='repair3/'+name)))
cleanup=(OLD/'check_desktop_cleanup.ps1').read_text().replace('qa_repair_2/kit1103_acceptance','qa_repair_3/acceptance')
(HERE/'check_desktop_cleanup.ps1').write_text(cleanup)
(HERE/'desktop_helper_preflight.json').write_text(json.dumps({'status':'PASS','syntax_ast':2,'public_api_basis':'installed omni.ext._extensions.pyi get_enabled_extension_id/get_extension_dict/get_extension_path; public carb.tokens.resolve; Sdf.AttributeSpec HasInfo/GetInfo','profile_admission':'candidate public methods at launch boundary','native':'NOT_EXECUTED'},indent=2))
