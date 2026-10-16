"""File-only controlled diagnostic preparation. No tests/gate/native launch."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil
ROOT=Path('D:/ov/LLM-PDA-Simulator')
T=ROOT/'docs/qa/evidence/TASK-0028';OLD=T/'owner_override_2_20261003/qa/carry_reconnect_7'
B=Path(__file__).parent;NEW=B/'idle_navigation_diagnostic_1'
REF=OLD/'runs/20261004T035734181539Z-d46e44e9998b49ffb9ee3403df3dbceb'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p in OLD.iterdir():
    if p.is_file() and (p.suffix=='.py' or p.name=='public_binding_receipt.json'):
        shutil.copyfile(p,NEW/p.name)
expected=json.loads((B.parent/'source_before.json').read_text(encoding='utf-8-sig'))
source_rows=[dict(r,actual=sha(ROOT/r['path'])) for r in expected]
assert len(source_rows)==9 and all(r['sha256']==r['actual'] for r in source_rows)
design=B.parent/'research/idle-navigation-controlled-design-r2.md'
assert sha(design)=='60f6de5d11f7b69afc3950ed65cb885a756f3050f55961ed036055bde5c8f24b'
s=json.loads((REF/'native_evidence.json').read_text());records={}
for row in s['public_control_records']:
    if row['label'] in ('reference_source_prepared','reference_source_running_end','running_samples','saved_prepare','warning_prepared'):
        p=REF/row['artifact'];assert sha(p)==row['sha256'];records.setdefault(row['label'],[]).append(dict(row,path=str(p)))
ref_samples=json.loads(Path(records['running_samples'][0]['path']).read_text())
assert len(ref_samples)==7 and ref_samples[0]['actual_simulation_time']<5 and ref_samples[-1]['actual_simulation_time']>ref_samples[0]['actual_simulation_time']
assert all(r['actual_physx']['ret_val'] is True for r in ref_samples)
gate_path=T/'owner_override_2_20261003/orchestrator/pre_qa_scale_1.json';gate=json.loads(gate_path.read_text())
assert gate['result']=='PRE_QA_READY' and len(gate['evidence'])==154 and not gate['failed_required_ids']
DIGEST='91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-scale-override2-preqa-anchor.json')
canonical=hashlib.sha256(json.dumps(json.loads(anchor.read_text(encoding='utf-8-sig')),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
assert canonical==DIGEST==gate['approved_anchor_digest']
receipt={'scope':'Existing complete same-source partial XR-off reference reused, NOT a completed baseline/numeric accuracy oracle',
    'reference_run':str(REF),'reference_native_evidence_sha256':sha(REF/'native_evidence.json'),
    'reference_prepared':records['reference_source_prepared'][0],
    'reference_running':records['reference_source_running_end'][0],
    'reference_samples':records['running_samples'][0],
    'same_saved_inputs':records['saved_prepare'][0], 'warning_prepared':records['warning_prepared'][0],
    'source_rows':source_rows,'gate_path':str(gate_path),'gate_sha256':sha(gate_path),'canonical_anchor':canonical,
    'readiness_label':'REUSED_PREDECESSOR_FOR_UNCHANGED_CANDIDATE_DIAGNOSTIC; no successor gate/test execution or new PRE_QA_READY claim',
    'limitations':'Original reference actual frame/dt schedule differs; matching source/control means applicability only. Complete moving-value/writer review remains blocking.'}
(NEW/'reference_reuse_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')

def revise(name,change):
    p=NEW/name;old=p.read_text(encoding='utf-8');new=change(old)
    assert old!=new;ast.parse(new,filename=str(p));p.write_text(new,encoding='utf-8')
    (NEW/(name+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='immutable_r7/'+name,tofile='controlled_diagnostic/'+name)),encoding='utf-8')

def outer(old):
    x=old
    x=x.replace('from public_exclusive_binding_r2 import PublicExclusiveBinding','from public_exclusive_binding_r2 import PublicExclusiveBinding\nfrom zero_navigation_probe import ZeroNavigationProbe',1)
    x=x.replace('owner=core=xrs=stage=binding=None;before=before_texts=closure=None;original={};exit_code=0','owner=core=xrs=stage=binding=refresh=None;before=before_texts=closure=None;original={};exit_code=0;last_public_trial=None',1)
    needle='    try:\n        await updates(10)'
    replacement='''    def release_refresh():
        nonlocal refresh
        if refresh is None:return
        obj=refresh
        streams=[('QA_presync',obj.stream,obj.name)]
        prior=named_callback_snapshot(streams,carb.events.ISubscription,utc)
        before_release=obj.snapshot()
        try:obj.release()
        except Exception as exc:cleanup_record('probe_unsubscribe',{'type':type(exc).__name__,'message':str(exc)},False)
        after=named_callback_snapshot(streams,carb.events.ISubscription,utc)
        STATE['controlled_navigation']=obj.snapshot()
        cleanup_record('probe_named_subscription_one_to_zero',{'before':prior,'after':after,'before_release':before_release,'after_release':obj.snapshot()},
            prior['captured'] and prior['named_total']==1 and after['captured'] and after['named_total']==0 and obj.unsubscribe_error is None and obj.subscription is None)
        refresh=None
    try:
        await updates(10)'''
    assert x.count(needle)==1;x=x.replace(needle,replacement,1)
    needle='        def hard_guard():\n            if time.monotonic()-fixture_begin>=240:raise AssertionError(\'fixture_hard240\')'
    replacement=needle+"\n            if refresh is not None and (refresh.loss or refresh.error):raise RuntimeError('Controlled pre-sync loss/error: '+str(refresh.snapshot()))"
    assert x.count(needle)==1;x=x.replace(needle,replacement,1)
    needle="                row['scale']=scale_observe(core,xrs,stage,plain,utc)"
    replacement=needle+"\n                if refresh is not None:row['controlled_navigation']=refresh.snapshot()"
    assert x.count(needle)==1;x=x.replace(needle,replacement,1)
    start=x.index('        await carry.prepare(binding,ROOT,new_context(1),APP,emit)')
    end=x.index('        before,before_texts=source(stage,\'before_xr_carry\')',start)
    x=x[:start]+'''        # Reuse complete immutable XR-off source/control/sample evidence, no run.
        reuse=json.loads((Path(__file__).parent/'reference_reuse_receipt.json').read_text())
        def reference_record(key):
            row=reuse[key];path=Path(row['path'])
            check('reused_reference_hash_'+key,hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],row)
            return json.loads(path.read_text())
        ref_pre=reference_record('reference_prepared');ref_run=reference_record('reference_running')
        emit('reference_reuse',reuse)
        await carry.prepare(binding,ROOT,new_context(2),APP,emit)
'''+x[end:]
    needle="        xr_pre=moving.opinions(stage,plain);emit('xr_source_prepared',xr_pre)"
    replacement=needle+"\n        check('same_source_reference_prepared',xr_pre['root']==ref_pre['root'] and xr_pre['edit_target']==ref_pre['edit_target'] and xr_pre['texts']==ref_pre['texts'],{'current':xr_pre['layers'],'reference':ref_pre['layers']})"
    assert x.count(needle)==1;x=x.replace(needle,replacement,1)
    needle="        await output_pair('carry_before',1)\n        xr_first"
    replacement='''        await output_pair('carry_before',1)
        pre_refresh=scale_observe(core,xrs,stage,plain,utc)
        check('pre_refresh_pose_readable',not pre_refresh['errors'],pre_refresh['errors'])
        emit('pre_refresh_scale',pre_refresh)
        refresh=ZeroNavigationProbe(core,owner,openxr,context,stage,carry.DRIVER,
            carb.events.type_from_string('xr.pre_sync_update'),'TASK0028_QA_PRESYNC_ZERO_'+RUN,fixture_begin+240)
        STATE['controlled_navigation']=refresh.snapshot()
        for _ in range(3):
            await APP.next_update_async();binding.update_guard();hard_guard()
        emit('paused_refresh_delivery',refresh.snapshot())
        if refresh.deliveries==0 or refresh.calls==0:
            STATE['current_event_phase']='NOT_EXECUTED_NO_ELIGIBLE_DELIVERY'
            raise RuntimeError('Current pre-sync phase inconclusive: no eligible delivered call')
        facts,texts=source(stage,'after_paused_zero_refresh')
        write('canonical_source_after_paused_zero_refresh.json',{'facts':facts,'texts':texts})
        same_source(before,facts,before_texts,texts)
        post_refresh=scale_observe(core,xrs,stage,plain,utc)
        check('post_refresh_pose_readable',not post_refresh['errors'],post_refresh['errors'])
        check('physical_head_unchanged_paused_zero_refresh',post_refresh['head']['physical']['matrix']==pre_refresh['head']['physical']['matrix'],None)
        check('one_initial_view_after_paused_zero_refresh',all(owner.get_status()[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),owner.get_status())
        emit('post_refresh_scale',post_refresh)
        xr_first'''
    assert x.count(needle)==1;x=x.replace(needle,replacement,1)
    start=x.index("        emit('xr_abort',await carry.ordinary_abort(binding,APP,emit))")
    end=x.index('    except Exception as exc:',start)
    x=x[:start]+'''        STATE['actual_device_identity']=json.loads((OUT/'meta_device_identity.json').read_text()) if (OUT/'meta_device_identity.json').exists() else None
        check('actual_Meta_VR_Glasses_identity',STATE['actual_device_identity'] is not None and STATE['actual_device_identity'].get('verified') is True,STATE['actual_device_identity'])
        STATE['fixture_elapsed']=time.monotonic()-fixture_begin;hard_guard()
        STATE['status']='CONTROLLED_IDLE_NAV_COLLECTED_PENDING_RENDER_HEAD_OFFSET_SOURCE_LOG_PROCESS_REVIEW'
'''+x[end:]
    needle='    finally:\n        if owner is not None:'
    replacement='''    finally:
        release_refresh()  # Independent probe ownership released BEFORE candidate stop.
        if binding is not None and binding.service is not None:
            try:
                last_public_trial=await carry.ordinary_abort(binding,APP,emit)
                cleanup_record('actual_public_logger_after_abort',last_public_trial,last_public_trial['logger']['active'] is False)
                # Ordinary driving/ABORT source values remain separately reviewable.
                # Freeze correctly timed complete paused source for XR-stop-only guards.
                snap,texts=source(stage,'after_driving_abort_before_xr_stop')
                write('canonical_source_after_driving_abort.json',{'facts':snap,'texts':texts})
                emit('after_driving_abort_source',moving.opinions(stage,plain))
                check('paused_abort_protected_camera_ISO_edit',snap['timeline_playing'] is False and snap['iso']==before['iso'] and snap['edit_target']==before['edit_target'] and snap['root']==before['root'] and snap['authored_transforms'][carry.DRIVER]==before['authored_transforms'][carry.DRIVER],snap)
                before,before_texts=snap,texts
                STATE['moving_source_review']='PENDING_REVIEW_AFTER_NATIVE_EXIT'
            except Exception as exc:cleanup_record('ordinary_public_abort_observation',{'type':type(exc).__name__,'message':str(exc)},False)
        if owner is not None:'''
    assert x.count(needle)==1;x=x.replace(needle,replacement,1)
    x=x.replace("snap,texts=source(stage,'after_stop');same_source(before,snap,before_texts,texts);write('canonical_source_after_stop.json',{'facts':snap,'texts':texts})","snap,texts=source(stage,'after_stop');write('canonical_source_after_stop.json',{'facts':snap,'texts':texts});same_source(before,snap,before_texts,texts)",1)
    x=x.replace("                last_public_trial=binding.service.trial_status() if binding.service is not None else None\n",'',1)
    x=x.replace("                    facts,texts=source(stage,'after_service_shutdown');same_source(before,facts,before_texts,texts)\n                    write('canonical_source_after_service_shutdown.json',{'facts':facts,'texts':texts})","                    facts,texts=source(stage,'after_service_shutdown')\n                    write('canonical_source_after_service_shutdown.json',{'facts':facts,'texts':texts})\n                    same_source(before,facts,before_texts,texts)",1)
    return x
revise('meta_visible_probe.py',outer)

def wrapper(old):
    x=old.replace("tier1_path=HERE.parent/'tier1_scale_override2_summary.json'", "tier1_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa/tier1_scale_override2_summary.json'",1)
    x=x.replace("    assert tier1['source_checkpoint_matches'] is True", "    assert tier1['source_checkpoint_matches'] is True\n    source_before=json.loads((HERE.parent.parent/'source_before.json').read_text(encoding='utf-8-sig'))\n    assert len(source_before)==9 and all(hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in source_before)",1)
    x=x.replace('Fresh Root readiness path must be supplied by dispatch','Root-approved historical154 path for unchanged-candidate diagnostic must be supplied',1)
    x=x.replace("'fresh_tier1_receipt':str(tier1_path),'fresh_tier1_sha256':tier1_sha256", "'reused_predecessor_tier1_receipt':str(tier1_path),'reused_predecessor_tier1_sha256':tier1_sha256,'readiness_context':'UNCHANGED_CANDIDATE_CONTROLLED_DIAGNOSTIC; not successor acceptance or fresh gate execution'",1)
    return x
revise('run_meta_visible.py',wrapper)
rows=[]
for p in NEW.glob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    rows.append({'path':str(p),'sha256':sha(p)})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARATION_ONLY_NO_EXECUTION',
    'design_sha256':sha(design),'files':rows,'source_reuse_receipt':str(NEW/'reference_reuse_receipt.json'),
    'scope':'XR-on-only one current pre-sync zero-navigation diagnostic; no reference rerun/reconnect/desktop/baseline/manual input',
    'launch_command':[str(Path('C:/Users/Dhru/AppData/Local/Programs/Python/Python312/python.exe')),'-B',str(NEW/'run_meta_visible.py'),str(gate_path)],
    'native_launch':'HOLD_ROOT_EXACT_REVIEW','old154_source_applicability':'MATCH, historical receipt verified file-only; no new readiness claim',
    'head_relative_residuals':'Raw existing-sample diagnostics only; no new exact equality/tolerance gate'},indent=2),encoding='utf-8')
print(json.dumps({p.name:sha(p) for p in (NEW/'meta_visible_probe.py',NEW/'run_meta_visible.py',NEW/'zero_navigation_probe.py')},indent=2))
