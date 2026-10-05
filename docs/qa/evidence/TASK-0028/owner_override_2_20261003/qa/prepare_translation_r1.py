"""File-only preparation of owner-approved monitored translation phase."""
import difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE/'scale_shutdown_smoke_1';NEW=HERE/'translation_observation_1'
NEW.mkdir(exist_ok=True)
for f in OLD.glob('*.py'):(NEW/f.name).write_bytes(f.read_bytes())
s=(OLD/'meta_visible_probe.py').read_text(encoding='utf-8-sig')
s=s.replace("'bound_seconds':50","'bound_seconds':180")
a=s.index('        # Initial scale/output smoke only;')
b=s.index('    except Exception as exc:\n        exit_code=1;',a)
s=s[:a]+'''        # One owner-approved translation phase, no keyboard automation or physics start.
        next_sample=activation;phases={};ack_seen=None;ready=False
        def body_read():
            try:
                from omni.physx.scripts.ifaces import get_physx_interface
                value=get_physx_interface().get_rigidbody_transformation('/World/WizardVehicle1/Vehicle')
                if type(value) is not dict or value.get('ret_val') is not True:
                    return {'status':'NOT_CAPTURED','raw':plain(value),'reason':'Paused physics not initialized/valid; no start/step/fallback'}
                position=plain(value['position']);rotation=plain(value['rotation'])
                if len(position)!=3 or len(rotation)!=4 or not all(type(x) in (float,int) and math.isfinite(x) for x in position+rotation):raise ValueError('Invalid declared public PhysX shape/numbers')
                return {'status':'CAPTURED','ret_val':True,'position':position,'rotation_xyzw':rotation,'units':'Raw public global components; stage MPU recorded separately'}
            except Exception as exc:return {'status':'NOT_CAPTURED','type':type(exc).__name__,'reason':str(exc)[:512]}
        def boundary(label,values):
            begin=time.monotonic();snap,texts=source(stage,label);same_source(before,snap,before_texts,texts)
            cache=UsdGeom.XformCache()
            world={path:plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(path))) for path in ('/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera')}
            scale=scale_observe(core,xrs,stage,plain,utc)
            check('public_scale_observation_supported_'+label,not scale['errors'],scale)
            check('head_phase_driver_anchor_'+label,core.get_stage_anchor_prim_path()=='/World/WizardVehicle1/Vehicle/DriverCamera',core.get_stage_anchor_prim_path())
            record={'elapsed':time.monotonic()-activation,'utc':utc(),'native':values,'scale':scale,'world':world,'source':snap,'actual_physx':body_read()}
            if phases:
                check('head_only_world_unchanged_'+label,world==phases['baseline']['world'],world)
                oldbody=phases['baseline']['actual_physx'];newbody=record['actual_physx']
                if oldbody['status']=='CAPTURED' and newbody['status']=='CAPTURED':check('head_only_actual_physx_unchanged',oldbody['position']==newbody['position'] and oldbody['rotation_xyzw']==newbody['rotation_xyzw'],{'before':oldbody,'after':newbody})
                else:record['actual_physx_isolation']='NOT_CAPTURED: paused reader unavailable; dynamic controlled-trial proof remains separate'
            for eye in ('hmdLeft','hmdRight'):
                stem=OUT/(label+'_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
                STATE['capture_requests'].append({'phase':label,'eye':eye,'stem':str(stem),'utc':utc()})
            phases[label]=record;STATE['translation_phases']=phases
            write(label+'_phase.json',record);save()
            STATE.setdefault('probe_work',[]).append({'operation':'translation_boundary_'+label,'seconds':time.monotonic()-begin,'utc':utc()})
        while time.monotonic()-activation<160:
            await APP.next_update_async();now=time.monotonic()
            if now-activation>=160 or (OUT/'external_stop.json').exists():break
            if now<next_sample:continue
            values=native(owner,core,xrs,openxr);status=values['adapter'];values['elapsed_since_activation']=now-activation
            check('candidate_no_duplicate_initialization',all(type(status[k]) is int and 0<=status[k]<=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)
            check('no_candidate_runtime_error',not status['runtime_error'] and not status['cleanup_error'],status)
            check('active_native_prevention_false',all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
            check('active_scale_true_one',xrs.get_setting(('profile/persistent/scale/relative','vr')) is True and type(xrs.get_setting(('profile/persistent/scale/factor','vr'))) is float and xrs.get_setting(('profile/persistent/scale/factor','vr'))==1.0,None)
            if len(STATE['samples'])>=180:break
            STATE['samples'].append(values)
            if values['session_handle']!=0 and values['xr_enabled'] is True and not (OUT/'native_identity_ready.json').exists():
                write('native_identity_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                write('enabled_graph_actual_session.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
            eligible=values['display_enabled'] is True and values['head'] is not None and type(values['head']['validity_flags']) is int and values['head']['validity_flags']&3==3 and status['output_confirmed'] is True and all(status[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count'))
            if eligible and not phases and now-activation<150:
                boundary('baseline',values)
            if 'baseline' in phases and not ready and all((OUT/('baseline_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
                write('translation_baseline_ready.json',{'run_id':RUN,'utc':utc(),'elapsed':now-activation,'baseline':phases['baseline'],'root_action':'Verify actual frontend scene before user W prompt; no arrow/mouse rotation','remaining_seconds':180-(now-activation)})
                ready=True
            marker=OUT/'translation_completed.json'
            if eligible and ready and marker.exists() and 'translation' not in phases and now-activation<150:
                ack=json.loads(marker.read_text());check('owner_translation_ack',ack.get('phase')=='translation' and ack.get('input_verified') is True,ack)
                if ack_seen is None:ack_seen=time.monotonic()
                old=phases['baseline']['native']['head'];current=values['head']
                changed=current['translation']!=old['translation']
                if not changed and time.monotonic()-ack_seen<10:
                    next_sample=now+1;continue
                check('actual_translation_pose_changed',changed,{'before':old,'after':current,'owner_ack':ack})
                orientation_same=[r[:3] for r in current['matrix'][:3]]==[r[:3] for r in old['matrix'][:3]]
                check('translation_orientation_unconfounded',orientation_same,{'before':old['matrix'],'after':current['matrix'],'interpretation':'An extra user rotation is an observation confound, not inferred production defect'})
                values['owner_ack']=ack;boundary('translation',values)
            if 'translation' in phases and all((OUT/('translation_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
                write('translation_ready.json',{'run_id':RUN,'utc':utc(),'elapsed':time.monotonic()-activation,'observation':phases['translation'],'root_action':'Input complete; preserve owner report and release keys'})
                break
            next_sample=now+1
        STATE['active_end_elapsed']=time.monotonic()-activation
        if STATE['active_end_elapsed']>180:raise AssertionError('bounded_active180')
        check('translation_phase_complete',set(phases)=={'baseline','translation'},list(phases))
        check('actual_before_after_both_eye_files',all((OUT/(label+'_'+eye+'.png')).is_file() for label in ('baseline','translation') for eye in ('hmdLeft','hmdRight')),STATE['capture_requests'])
        STATE['actual_device_identity']=json.loads((OUT/'meta_device_identity.json').read_text()) if (OUT/'meta_device_identity.json').exists() else None
        check('actual_Meta_VR_Glasses_identity',STATE['actual_device_identity'] is not None and STATE['actual_device_identity'].get('verified') is True,STATE['actual_device_identity'])
''' +s[b:]
s=s.replace('SCALE_OUTPUT_SMOKE_PENDING_IMAGE_UI_LOG_AND_PROCESS_GATES','TRANSLATION_OBSERVED_PENDING_IMAGE_UI_GAIN_REVIEW_AND_PROCESS_GATES')
(NEW/'meta_visible_probe.py').write_text(s,encoding='utf-8')
(NEW/'meta_visible_probe.py.diff').write_text(''.join(difflib.unified_diff((OLD/'meta_visible_probe.py').read_text(encoding='utf-8-sig').splitlines(True),s.splitlines(True),fromfile='reviewed_smoke_probe',tofile='translation_probe')),encoding='utf-8')
rows=[{'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in sorted(NEW.glob('*.py'))]
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARATION_ONLY_LAUNCH_HOLD_ROOT_REVIEW','files':rows,'wrapper_byte_identical':(NEW/'run_meta_visible.py').read_bytes()==(OLD/'run_meta_visible.py').read_bytes(),'budget_seconds':180,'phase_admission_seconds':150,'loop_stop_seconds':160,'post_ack_effect_wait_seconds':10,'sample_cap':180,'input':'Owner W only on Root cue; no autonomous input/physics initialization'},indent=2),encoding='utf-8')
print(json.dumps(rows))
