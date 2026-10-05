"""Task-local public110.3 desktop smoke; no XR/profile/control owner creation."""
import asyncio,hashlib,json,sys,time,traceback,difflib,re
from pathlib import Path
import carb
import carb.settings
import carb.tokens
import carb.eventdispatcher
import omni.kit.app
import omni.timeline
import omni.usd
from pxr import Sdf,UsdGeom
ROOT=Path('D:/ov/LLM-PDA-Simulator');sys.path.insert(0,str(ROOT))
from tools import usd_source_fingerprint as fingerprint
APP=omni.kit.app.get_app();SETTINGS=carb.settings.get_settings();USD=omni.usd.get_context()
OUT=Path(SETTINGS.get('/llmpdaTask3Qa/out'));RUN=OUT.name
STATE={'run_id':RUN,'status':'RUNNING','checks':[],'cleanup':[],'write_retries':[]}
OBS=[]
SCENE=ROOT/'scenes/highway_v4_physics.usda';MANIFEST=ROOT/'scenes/highway_v4_interface.json'
REQUIRED=('/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera',
          '/World/WizardVehicle1/Vehicle/SimulatorCabin','/World/WizardVehicle1/Vehicle/ChassisCollision',
          '/World/DrivingDemo/CenterFrontVehicle','/World/DrivingDemo/LeftFrontVehicle',
          '/World/DrivingDemo/LeftRearVehicle','/World/DrivingDemo/RightFrontVehicle','/World/DrivingDemo/RightRearVehicle',
          '/World/DrivingDemo/CenterRearVehicle')

def write(name,value):
    path=OUT/name;tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,indent=2),encoding='utf-8')
    started=time.monotonic()
    for attempt in range(20):
        try:tmp.replace(path);return
        except PermissionError as exc:
            STATE['write_retries'].append({'file':name,'attempt':attempt+1,'winerror':getattr(exc,'winerror',None),'seconds':time.monotonic()-started})
            if getattr(exc,'winerror',None)!=5 or attempt==19:raise
            time.sleep(.01)
def save():write('native_evidence.json',STATE)
def check(name,passed,actual):
    STATE['checks'].append({'name':name,'passed':passed,'actual':actual});save()
    if not passed:raise AssertionError(name)
async def updates(count):
    for i in range(count):await APP.next_update_async()
def succeeded(value):return value[0] is True if type(value) is tuple else value is True
DESKTOP_PRESENTATION_ATTRIBUTE='/Render/OmniverseKit/HydraTextures/omni_kit_widget_viewport_ViewportTexture_0.resolution'
def comparison_copy(text):
    # Never parse/import/save/write this comparison-only string into any layer.
    lines=text.splitlines(True)
    starts=[i for i,line in enumerate(lines) if 'def RenderProduct "omni_kit_widget_viewport_ViewportTexture_0"' in line]
    if len(starts)!=1:raise RuntimeError('QA_TEST_ERROR: exact presentation prim header ambiguous')
    start=starts[0];indent=len(lines[start])-len(lines[start].lstrip())
    ends=[i for i in range(start+1,len(lines)) if lines[i].strip()=='}' and len(lines[i])-len(lines[i].lstrip())==indent]
    if not ends:raise RuntimeError('QA_TEST_ERROR: presentation block endpoint missing')
    endpoint=ends[0];matched=[]
    for i in range(start,endpoint):
        m=re.fullmatch(r'(\s*uniform int2 resolution = )\(-?\d+, -?\d+\)(\r?\n?)',lines[i])
        if m:matched.append(i);lines[i]=m.group(1)+'<OWNER_DESKTOP_PRESENTATION_ONLY>'+m.group(2)
    if len(matched)!=1:raise RuntimeError('QA_TEST_ERROR: exact presentation resolution line ambiguous')
    return ''.join(lines)
def viewport_observation(stage):
    try:
        from omni.kit.viewport.utility import get_active_viewport
        viewport=get_active_viewport()
        if viewport is None:return {'status':'NOT_CAPTURED','reason':'No public active viewport'}
        product=str(viewport.render_product_path)
        resolution=list(viewport.resolution);full_resolution=list(viewport.full_resolution)
        same_stage=viewport.stage==stage and viewport.usd_context.get_stage()==stage
        same_context=viewport.usd_context==USD
        positive_dimensions=all(type(v) is int and v>0 for v in resolution+full_resolution) and len(resolution)==2 and len(full_resolution)==2
        return {'status':'OBSERVED','render_product_path':product,'resolution':resolution,'full_resolution':full_resolution,
                'same_stage':same_stage,'same_context':same_context,'context_name':viewport.usd_context_name,
                'owned_exact_presentation':product==DESKTOP_PRESENTATION_ATTRIBUTE.rsplit('.',1)[0] and same_stage and same_context and positive_dimensions}
    except Exception as exc:return {'status':'NOT_CAPTURED','type':type(exc).__name__,'reason':str(exc)}

def source(stage,label):
    texts={str(Path(layer.realPath).resolve()):layer.ExportToString() for layer in stage.GetLayerStack() if layer.realPath and not layer.anonymous}
    iso=stage.GetPrimAtPath(REQUIRED[1]).GetAttribute('exposure:iso')
    facts={'label':label,'layers':{p:hashlib.sha256(text.encode()).hexdigest() for p,text in texts.items()},
           'edit_target':stage.GetEditTarget().GetLayer().identifier,'root':stage.GetRootLayer().identifier,
           'authored_local':{p:str(UsdGeom.Xformable(stage.GetPrimAtPath(p)).GetLocalTransformation()) for p in REQUIRED[:2]},
           'desktop_presentation':{'attribute':DESKTOP_PRESENTATION_ATTRIBUTE,'composed':list(stage.GetAttributeAtPath(DESKTOP_PRESENTATION_ATTRIBUTE).Get()),'viewport':viewport_observation(stage)},
           'iso':{'composed':iso.Get(),'type':str(iso.GetTypeName()),'has_authored_value':iso.HasAuthoredValueOpinion(),
            'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(iso.GetPath())) is not None]},
           'disk':fingerprint.compare(SNAPSHOT),'loaded':fingerprint.inspect_loaded_stage(SNAPSHOT,stage)}
    write('source_'+label+'.json',facts);return facts,texts
def source_equal(before,after,old,new,label):
    check('public_viewport_owns_presentation_'+label,after['desktop_presentation']['viewport'].get('owned_exact_presentation') is True,after['desktop_presentation'])
    keys=('edit_target','root','authored_local','iso')
    source_texts_agree=set(old)==set(new) and all(comparison_copy(old[p])==comparison_copy(new[p]) if Path(p)==SCENE else old[p]==new[p] for p in old)
    passed=source_texts_agree and all(before[k]==after[k] for k in keys) and after['disk']['ok'] and after['loaded']['closure_agrees']
    if old!=new:
        raw=[]
        for p in sorted(set(old)|set(new)):raw.extend(difflib.unified_diff(old.get(p,'').splitlines(True),new.get(p,'').splitlines(True),fromfile='before/'+p,tofile=label+'/'+p))
        (OUT/('source_raw_'+label+'.diff')).write_text(''.join(raw),encoding='utf-8')
    write('desktop_presentation_'+label+'.json',{'before':before['desktop_presentation'],'after':after['desktop_presentation'],'owner_scope':'only exact desktop presentation attribute; all other serialized bytes/scientific/ISO state exact; no XR exemption'})
    if not passed:
        diff=[]
        for p in sorted(set(old)|set(new)):diff.extend(difflib.unified_diff(old.get(p,'').splitlines(True),new.get(p,'').splitlines(True),fromfile='before/'+p,tofile=label+'/'+p))
        (OUT/('source_failure_'+label+'.diff')).write_text(''.join(diff),encoding='utf-8')
        write('source_failure_'+label+'.json',{'before':before,'after':after,'before_texts':old,'after_texts':new})
    check('source_immutable_'+label,passed,after)
def read_cleanup(name,action,predicate=lambda value:True):
    try:
        value=action();passed=predicate(value);STATE['cleanup'].append({'name':name,'passed':passed,'actual':value})
        if not passed:STATE['status']='FAIL'
    except Exception as exc:
        STATE['cleanup'].append({'name':name,'passed':False,'type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()});STATE['status']='FAIL'
def on_pre(event):
    count=len(OBS);OBS.clear();STATE['qa_release']={'before':count,'after':len(OBS)};save()
    carb.log_info('TASK0028_DESKTOP PRE_SHUTDOWN '+RUN)
def on_post(event):STATE['post_quit_observed']=True;save()
SNAPSHOT=fingerprint.freeze(SCENE,MANIFEST,root=ROOT)
write('source_frozen.json',SNAPSHOT)

def complete_enabled_graph(manager,provenance):
    # Public installed NVIDIA omni.kit.test/exttests.py:599 uses name and id.
    installed=list(manager.get_extensions())
    if len(installed)>4096:raise RuntimeError('QA_TEST_ERROR: public installed graph exceeds4096 cap')
    expected_by_id={p['id']:p for p in provenance['resolved_packages']}
    rows=[];seen=set()
    for entry in installed:
        name,entry_id=entry['name'],entry['id']
        if not isinstance(name,str) or not isinstance(entry_id,str):
            raise TypeError('QA_TEST_ERROR: public extension name/id not strings')
        enabled_id=manager.get_enabled_extension_id(name)
        if not enabled_id or enabled_id!=entry_id:continue
        if enabled_id in seen:raise RuntimeError('QA_TEST_ERROR: duplicate enabled public extension ID')
        seen.add(enabled_id)
        native=manager.get_extension_dict(enabled_id);path=manager.get_extension_path(enabled_id)
        if not isinstance(path,str) or not path:raise RuntimeError('QA_TEST_ERROR: enabled extension path missing')
        package_id=native['package/packageId'] if native else None
        target=Path(path).resolve();row={'name':name,'enabled_id':enabled_id,'package_id':package_id,
            'logical_path':path,'canonical_path':str(target)}
        hashes={}
        for relative in ('config/extension.toml','extension.toml','config/extension.gen.toml','extension.gen.toml'):
            file=target/relative
            if file.is_file():
                hashes[relative]=hashlib.sha256(file.read_bytes()).hexdigest()
        row['config_hashes']=hashes
        if package_id in expected_by_id:
            package=expected_by_id[package_id];row['scope']='frozen214_receipt'
            row['matches']=package_id==package['id'] and target==Path(package['target']).resolve()
        else:
            row['scope']='outside214_receipt';row['matches']=None
            row['archive_path_observed']=None
            gen=next((target/p for p in ('config/extension.gen.toml','extension.gen.toml') if (target/p).is_file()),None)
            if gen:
                import tomllib
                row['archive_path_observed']=tomllib.loads(gen.read_text()).get('package',{}).get('archivePath')
            row['full_prior_payload_or_archive_hash']='NOT_CAPTURED unless separate frozen byte authority provides it'
        rows.append(row)
    return {'installed_count':len(installed),'enabled_count':len(rows),'enumeration':'actual public get_extensions; entry name to get_enabled_extension_id compared with actual entry id',
        'rows':rows,'receipt_subset_matches':all(r['matches'] is True for r in rows if r['scope']=='frozen214_receipt'),
        'outside_receipt_count':sum(r['scope']=='outside214_receipt' for r in rows),
        'complete_graph_provenance_verdict':'PENDING independent origin/byte review of outside-receipt rows'}

async def main():
    initial=None;old=None
    try:
        bus=carb.eventdispatcher.get_eventdispatcher()
        OBS.extend((bus.observe_event(event_name=omni.kit.app.GLOBAL_EVENT_PRE_SHUTDOWN,on_event=on_pre),
                    bus.observe_event(event_name=omni.kit.app.GLOBAL_EVENT_POST_QUIT,on_event=on_post)))
        carb.log_info('TASK0028_DESKTOP RUN_START '+RUN)
        await updates(5)
        identity={'kit_version':APP.get_kit_version(),'kit_hash':APP.get_kit_version_hash(),
                  'app_name':APP.get_app_name(),'app_version':APP.get_app_version(),
                  'python':list(sys.version_info[:3]),'saveUsdAttributes':SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'),
                  'ecoMode':SETTINGS.get('/rtx/ecoMode/enabled')}
        STATE['identity']=identity
        check('actual_1103_hash_and_abi',identity['kit_version']=='110.3.0+feature.371399.00c488ae.gl' and identity['kit_hash']=='00c488ae' and identity['python']==[3,12,13],identity)
        check('desktop_default_eco_true',identity['ecoMode'] is True,identity['ecoMode'])
        manager=APP.get_extension_manager();enabled=manager.get_enabled_extension_id('llm_pda.simulator')
        provenance=json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())
        packages={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']}
        tokens=carb.tokens.get_tokens_interface()
        profile={name:tokens.resolve('${'+name+'}') for name in ('data','cache','config','app','app_documents','app_program_data','kit','root')}
        profile['settings']={key:{'value':SETTINGS.get(key),'type':type(SETTINGS.get(key)).__name__} for key in ('/app/userConfigPath','/app/settings/persistent','/app/settings/loadUserConfig','/app/settings/saveUserConfig','/app/hydra/renderSettings/saveUsdAttributes','/rtx/ecoMode/enabled')}
        STATE['profile']=profile;save()
        portable=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103')
        check('actual_portable_data_path',Path(profile['data']).resolve().is_relative_to(portable.resolve()),profile)
        check('desktop_routing_default_true',identity['saveUsdAttributes'] is True,identity['saveUsdAttributes'])
        graph=complete_enabled_graph(manager,provenance)
        STATE['complete_enabled_graph']=graph;write('complete_enabled_graph.json',graph)
        check('actual_enabled_receipt_subset_identity',graph['receipt_subset_matches'],graph)
        # Outside-receipt provenance remains explicit pending independent review.

        peer_rows=[]
        for name in ('omni.physx','omni.physx.vehicle','omni.physx.stageupdate','omni.hydra.rtx',
                     'omni.usd.schema.render_settings.rtx','omni.kit.viewport.utility',
                     'omni.kit.xr.core','omni.kit.xr.system.openxr'):
            peer_id=manager.get_enabled_extension_id(name)
            if not peer_id:
                peer_rows.append({'name':name,'status':'NOT_ENABLED'})
                if name not in ('omni.kit.xr.core','omni.kit.xr.system.openxr'):
                    check('required_desktop_peer_enabled_'+name,False,peer_rows[-1])
                continue
            peer_dict=manager.get_extension_dict(peer_id);peer_path=manager.get_extension_path(peer_id)
            package_id=peer_dict['package/packageId'] if peer_dict else None
            row={'name':name,'enabled_id':peer_id,'package_id':package_id,'path':peer_path}
            peer_rows.append(row);STATE['native_peers']=peer_rows
            check('native_peer_identity_'+name,package_id==packages[name]['id'] and Path(peer_path).resolve()==Path(packages[name]['target']).resolve(),row)
        STATE['native_peers']=peer_rows
        extension_path=manager.get_extension_path(enabled) if enabled else None
        check('sole_requested_source_extension',enabled=='llm_pda.simulator-0.8.0' and extension_path is not None and Path(extension_path).resolve()==ROOT/'extension/llm_pda.simulator',{'id':enabled,'path':extension_path})
        check('scene_open',succeeded(await USD.open_stage_async(str(SCENE))),str(SCENE))
        await updates(5);stage=USD.get_stage()
        check('scene_identifier',Path(stage.GetRootLayer().realPath).resolve()==SCENE,str(stage.GetRootLayer().realPath))
        prims={p:stage.GetPrimAtPath(p).IsValid() for p in REQUIRED};check('required_prims',all(prims.values()),prims)
        initial,old=source(stage,'opened_paused')
        check('public_viewport_owns_startup_presentation',initial['desktop_presentation']['viewport'].get('owned_exact_presentation') is True,initial['desktop_presentation'])
        # Independent read-only anonymous copy canonicalizes original disk bytes;
        # no existing layer Import/Save/metadata or edit-target write is performed.
        disk_layer=Sdf.Layer.OpenAsAnonymous(str(SCENE));disk_text=disk_layer.ExportToString()
        if old[str(SCENE.resolve())]!=disk_text:
            (OUT/'source_failure_opened_disk.diff').write_text(''.join(difflib.unified_diff(disk_text.splitlines(True),old[str(SCENE.resolve())].splitlines(True),fromfile='disk',tofile='loaded')),encoding='utf-8')
        check('loaded_root_other_than_owner_desktop_presentation_matches_disk_canonical',comparison_copy(old[str(SCENE.resolve())])==comparison_copy(disk_text),{'disk_canonical':hashlib.sha256(disk_text.encode()).hexdigest(),'loaded':initial['layers'][str(SCENE.resolve())],'presentation':initial['desktop_presentation'],'raw_equal':old[str(SCENE.resolve())]==disk_text})
        await updates(10);current,texts=source(stage,'idle');source_equal(initial,current,old,texts,'idle')
        timeline=omni.timeline.get_timeline_interface();timeline.stop();await updates(3)
        begin=float(timeline.get_current_time());timeline.play();samples=[]
        for i in range(30):
            await APP.next_update_async();samples.append({'time':float(timeline.get_current_time()),'playing':timeline.is_playing()})
        STATE['timeline_samples']=samples
        check('simulation_play',any(r['playing'] for r in samples) and max(r['time'] for r in samples)>begin,samples)
        timeline.stop();await updates(3);check('simulation_stop',not timeline.is_playing(),timeline.is_playing())
        source(stage,'after_physics_stop')  # actual baseline engine motion, not XR equality
        check('scene_reopen_reset',succeeded(await USD.reopen_stage_async()),True)
        await updates(5);stage=USD.get_stage();current,texts=source(stage,'after_reopen');source_equal(initial,current,old,texts,'after_reopen')
        STATE['status']='PASS_SMOKE_PENDING_NATIVE_LOG_AND_PROCESS_GATES'
    except Exception as exc:
        STATE['status']='FAIL';STATE['failure']={'type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()}
        carb.log_error('TASK0028_DESKTOP PROBE_FAILURE '+traceback.format_exc())
    finally:
        try:
            omni.timeline.get_timeline_interface().stop();await updates(2)
            read_cleanup('timeline_inactive',lambda:omni.timeline.get_timeline_interface().is_playing(),lambda value:value is False)
            if USD.get_stage() is not None:read_cleanup('source_before_close',lambda:source(USD.get_stage(),'before_close')[0],lambda value:value['disk']['ok'] and value['loaded']['closure_agrees'])
        except Exception as exc:STATE['cleanup'].append({'name':'preclose','passed':False,'message':str(exc)});STATE['status']='FAIL'
        try:
            result=await asyncio.wait_for(USD.close_stage_async(),timeout=30)
            read_cleanup('stage_close',lambda:result,succeeded)
            await updates(3);read_cleanup('stage_actually_closed',lambda:USD.get_stage() is None,lambda value:value is True)
        except Exception as exc:STATE['cleanup'].append({'name':'stage_close','passed':False,'message':str(exc)});STATE['status']='FAIL'
        read_cleanup('disk_final',lambda:fingerprint.compare(SNAPSHOT),lambda value:value['ok'])
        STATE['app_quit_request']={'monotonic':time.monotonic()};save()
        APP.post_quit(1 if STATE['status']=='FAIL' else 0)
asyncio.ensure_future(main())


