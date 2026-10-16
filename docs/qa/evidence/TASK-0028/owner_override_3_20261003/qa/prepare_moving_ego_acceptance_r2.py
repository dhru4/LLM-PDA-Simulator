"""Preparation-only candidate-owned carry/reconnect successor. No native execution."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import shutil

BASE=Path(__file__).resolve().parent
OLD=BASE/'idle_navigation_diagnostic_3'
NEW=BASE/'moving_ego_acceptance_2'
DESIGN=BASE.parent/'research/moving-ego-anchor-proposal-r1.md'
EXPECTED='46f9c42a0b65b2e7a7d746a2522265c925eb662d6f6b5d46b2d0ad962407b2f8'
assert hashlib.sha256(DESIGN.read_bytes()).hexdigest()==EXPECTED
NEW.mkdir(exist_ok=False)
old_cp=json.loads((OLD/'preparation_checkpoint.json').read_text(encoding='utf-8'))
for row in old_cp['files']:
    source=Path(row['path'])
    assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256']
    if source.name=='zero_navigation_probe.py':continue
    shutil.copyfile(source,NEW/source.name)
probe=NEW/'meta_visible_probe.py'
text=probe.read_text(encoding='utf-8')
text=text.replace('from zero_navigation_probe import ZeroNavigationProbe\n','').replace('from omni.kit.xr.core import XRCoreEventType\n','')
text=text.replace('owner=core=xrs=stage=binding=refresh=None','owner=core=xrs=stage=binding=None')
begin=text.index('    def release_refresh():')
end=text.index('    try:\n',text.index('        refresh=None',begin))
text=text[:begin]+text[end:]
text=text.replace("            if refresh is not None and (refresh.loss or refresh.error):raise RuntimeError('Controlled pre-sync loss/error: '+str(refresh.snapshot()))\n",'')
text=text.replace("                if refresh is not None:row['controlled_navigation']=refresh.snapshot()\n",'')
text=text.replace('        release_refresh()  # Independent probe ownership released BEFORE candidate stop.\n','')
begin=text.index('        pre_refresh=scale_observe')
end=text.index('        xr_first,xr_last,xr_samples=',begin)
text=text[:begin]+text[end:]

marker="        physx=get_physx_interface();timeline=omni.timeline.get_timeline_interface()"
replacement="""        # Independently bind the ONE approved manifest ego Xform, never either-anchor fallback.
        from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest
        contract=load_scene_interface_manifest(ROOT/'scenes/highway_v4_interface.json')
        ego_roles=[role for role in contract.roles if role.role_id=='ego']
        driver_roles=[role for role in contract.roles if role.role_id=='ego.camera']
        check('manifest_exact_ego_and_driver_roles',len(ego_roles)==len(driver_roles)==1,
              {'ego_count':len(ego_roles),'driver_count':len(driver_roles)})
        anchor_path=ego_roles[0].path;driver_path=driver_roles[0].path
        ego_prim=stage.GetPrimAtPath(anchor_path);driver_prim=stage.GetPrimAtPath(driver_path)
        check('manifest_ego_anchor_validated',ego_roles[0].actor_kind=='ego' and anchor_path==carry.EGO
              and ego_prim and ego_prim.IsActive() and ego_prim.IsDefined() and ego_prim.IsA(UsdGeom.Xform),anchor_path)
        check('manifest_driver_initial_view_validated',driver_roles[0].actor_kind=='camera' and driver_path==carry.DRIVER
              and driver_prim and driver_prim.IsActive() and driver_prim.IsDefined() and driver_prim.IsA(UsdGeom.Camera)
              and driver_prim.GetParent()==ego_prim,driver_path)
        STATE['anchor_contract']={'native_anchor':anchor_path,'initial_view_driver':driver_path,
            'driver_local':str(UsdGeom.Xformable(driver_prim).GetLocalTransformation()),
            'source':'Public pinned scene-interface manifest; no native setters/QA interception'}
        physx=get_physx_interface();timeline=omni.timeline.get_timeline_interface()"""
assert text.count(marker)==1
text=text.replace(marker,replacement,1)
text=text.replace('core.get_stage_anchor_prim_path()==carry.DRIVER','core.get_stage_anchor_prim_path()==anchor_path')
text=text.replace("'running_driver_anchor_exact'","'running_manifest_ego_anchor_exact'").replace("'output_driver_anchor_'","'output_manifest_ego_anchor_'")
text=text.replace("                 'driver_usd_world':plain(cache.GetLocalToWorldTransform(driver)),",
    "                 'driver_usd_world':plain(cache.GetLocalToWorldTransform(driver)),\n"
    "                 'ego_usd_world':plain(cache.GetLocalToWorldTransform(ego_prim)),")
text=text.replace("                row['driver_xr_public_world']=matrix",
    "                row['driver_xr_public_world']=matrix\n"
    "                ego_matrix=plain(core.get_world_transform_matrix(anchor_path))\n"
    "                if len(ego_matrix)!=4 or any(len(r)!=4 for r in ego_matrix) or not all(math.isfinite(float(v)) for r in ego_matrix for v in r):\n"
    "                    raise ValueError('Invalid public XR ego world matrix')\n"
    "                row['ego_xr_public_world']=ego_matrix")
text=text.replace("                row['native']=native(owner,core,xrs,openxr)",
    "                row['native']=native(owner,core,xrs,openxr)\n"
    "                check('running_candidate_driver_and_anchor_receipts',row['native']['adapter']['driver_path']==driver_path and row['native']['adapter']['anchor_path']==anchor_path,row['native']['adapter'])")
text=text.replace("                    emit(label+'_native',values)",
    "                    check('output_candidate_driver_and_anchor_receipts_'+label,status['driver_path']==driver_path and status['anchor_path']==anchor_path,status)\n"
    "                    emit(label+'_native',values)")

oldtail="        STATE['status']='CONTROLLED_IDLE_NAV_COLLECTED_PENDING_RENDER_HEAD_OFFSET_SOURCE_LOG_PROCESS_REVIEW'"
assert text.count(oldtail)==1
newtail="""        # Existing reviewed explicit restart recipe, reached only after unchanged carry predicates.
        last_public_trial=await carry.ordinary_abort(binding,APP,emit)
        pending=owner.stop_viewing('QA ordinary public carry ABORT boundary')
        if pending is not None:await asyncio.wait_for(asyncio.shield(pending),timeout=30)
        check('inactive_after_carry_ABORT',core.is_xr_enabled() is False,core.is_xr_enabled())
        check('settings19_typed_restored_after_carry',all(SETTINGS.get(p)==original[p] and type(SETTINGS.get(p)) is type(original[p]) for p in original),None)
        check('ownership_cleared_before_reconnect',not any(owner.get_status()[key] for key in
              ('viewing','stopping','owned_anchor','owned_profile','owned_settings','cleanup_error')),owner.get_status())
        facts,texts=source(stage,'after_first_carry_stop');same_source(before,facts,before_texts,texts)
        write('canonical_source_after_first_carry_stop.json',{'facts':facts,'texts':texts})
        # Only ordinary existing simulator reset; no raw source restoration/normalization.
        binding.control('reset_trial');await updates(3)
        before,before_texts=source(stage,'before_explicit_reconnect')
        write('canonical_source_before_reconnect.json',{'facts':before,'texts':before_texts})
        activation=time.monotonic()
        STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':50,'phase':'explicit_reconnect'}
        check('explicit_reconnect_start',owner.start_viewing() is True,None)
        await output_pair('reconnect',2)
        reconnect_named=named_callback_snapshot(callback_streams,carb.events.ISubscription,utc)
        check('reconnect_same_three_named_callbacks_no_duplicates',reconnect_named['captured'] and all(row['named_count']==1 for row in reconnect_named['rows']),reconnect_named)
        STATE['fixture_elapsed']=time.monotonic()-fixture_begin;hard_guard()
        check('genuine_carry_and_reconnect_eye_files',all((OUT/(label+'_'+eye+'.png')).is_file() for label in ('carry_before','carry_after','reconnect') for eye in ('hmdLeft','hmdRight')),STATE['capture_requests'])
        STATE['status']='CARRY_RECONNECT_COLLECTED_PENDING_ATTRIBUTION_IMAGE_LOG_PROCESS_REVIEW'"""
text=text.replace(oldtail,newtail)
# Establish strict paused XR-only baseline at actual ordinary ABORT boundary before first stop.
line="        last_public_trial=await carry.ordinary_abort(binding,APP,emit)"
text=text.replace(line,line+"\n        before,before_texts=source(stage,'after_carry_ordinary_abort_before_stop')\n"
    "        write('canonical_source_after_carry_abort_before_stop.json',{'facts':before,'texts':before_texts})",1)
assert not any(token in text for token in ('ZeroNavigationProbe','XRCoreEventType','release_refresh','schedule_apply_viewport_navigation','schedule_teleport_to_view','controlled_navigation'))
probe.write_text(text,encoding='utf-8')

wrapper=NEW/'run_meta_visible.py'
text=wrapper.read_text(encoding='utf-8')
begin=text.index("    tier1_path=ROOT/")
end=text.index("    run=datetime.now",begin)
text=text[:begin]+"    raise RuntimeError('PREPARATION_ONLY: await Root frozen successor gate, independently supplied trusted digest and exact source checkpoint; historical154 cannot admit changed candidate')\n"+text[end:]
wrapper.write_text(text,encoding='utf-8')
for name in ('meta_visible_probe.py','run_meta_visible.py'):
    path=NEW/name;ast.parse(path.read_text(encoding='utf-8'))
    diff=''.join(difflib.unified_diff((OLD/name).read_text(encoding='utf-8').splitlines(True),path.read_text(encoding='utf-8').splitlines(True),fromfile='diagnostic3/'+name,tofile='moving_ego_acceptance_1/'+name))
    (NEW/(name+'.diff')).write_text(diff,encoding='utf-8')
files=[{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(NEW.iterdir()) if path.suffix in ('.py','.json')]
checkpoint={'status':'PREPARATION_ONLY_NO_TESTS_OR_NATIVE','design_sha256':EXPECTED,'files':files,
    'candidate_gate':'PENDING_ROOT_SUCCESSOR_PRE_QA_READY','trusted_expected_digest':'NOT_SUPPLIED_YET; no derivation/default',
    'candidate_checkpoint':'PENDING_IMPLEMENTATION_ROOT_REVIEW','launch':'BLOCKED_IN_WRAPPER; no launch authority',
    'source_reference':'Existing immutable partial r7 XR-off reference reused; no reference rerun/numeric trajectory equality',
    'scope':'Failed XR-on carry first, then previously required explicit reconnect only if carry predicates pass; independent genuine-image/source-writer/log/process review remains blocking',
    'native_controls':'Candidate-only exactly one initial teleport per connection; ZERO QA navigation/teleport/set-anchor/interception',
    'expected_native_anchor':'Single independently validated manifest ego Xform only',
    'initial_view':'Exact manifest ego.camera DriverCamera with protected fixed-local offset',
    'bounds':'Existing fixture240, drive5sim/60wall, output45/max50, stop30, post-quit30 unchanged',
    'numeric_gates':'No new residual threshold/tolerance; raw public ego/core/USD values accompany existing driver and PhysX observations',
    'sidecars':'Exact public_binding_receipt and reference_reuse_receipt included in checkpoint'}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
print(json.dumps({'status':checkpoint['status'],'files':[row for row in files if Path(row['path']).name in ('meta_visible_probe.py','run_meta_visible.py')]}))
