"""Approved QA-only successor; file preparation and AST checks, no native run."""
import ast,difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE/'candidate_initial_view_acceptance_1'
DEST=HERE/'head_observation_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    DEST.mkdir(exist_ok=False)
    for name in ('collector.py','graph_readonly.py','callback_snapshot.py','collect_identity.py','collect_layer.py'):
        (DEST/name).write_bytes((BASE/name).read_bytes())
    old=(BASE/'meta_visible_probe.py').read_text()
    new=old.replace("'bound_seconds':50","'bound_seconds':120")
    new=new.replace("    save()\n    if not value: raise AssertionError(name)","    if not value:\n        save()\n        raise AssertionError(name)")
    start=new.index('        next_sample=activation')
    end=new.index("        STATE['active_end_elapsed']",start)
    loop='''        # Lightweight detached public observations; expensive guards only at phases.
        phases=[];next_sample=activation;phase_data={};ready=None
        def phase_boundary(label,values):
            begin=time.monotonic()
            snap,texts=source(stage,label);same_source(before,snap,before_texts,texts)
            cache=UsdGeom.XformCache()
            world={p:plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p))) for p in ('/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera')}
            if phases:check('head_only_world_unchanged_'+label,world==phase_data['baseline']['world'],world)
            phase_data[label]={'elapsed':time.monotonic()-activation,'source':snap,'native':values,'world':world}
            for eye in ('hmdLeft','hmdRight'):
                stem=OUT/(label+'_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
                STATE['capture_requests'].append({'phase':label,'eye':eye,'stem':str(stem),'utc':utc()})
            phases.append(label)
            STATE.setdefault('probe_work',[]).append({'operation':'phase_boundary_'+label,'seconds':time.monotonic()-begin,'utc':utc()})
            STATE['head_phases']=phase_data;save()
        while time.monotonic()-activation<110:
            await APP.next_update_async();now=time.monotonic()
            if now-activation>=110 or (OUT/'external_stop.json').exists():break
            if now<next_sample:continue
            begin=time.monotonic();values=native(owner,core,xrs,openxr)
            values['elapsed_since_activation']=now-activation
            status=values['adapter']
            check('candidate_no_duplicate_initialization',all(type(status[k]) is int and 0<=status[k]<=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)
            check('no_candidate_runtime_error',not status['runtime_error'] and not status['cleanup_error'],status)
            check('active_native_prevention_false',all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
            STATE['samples'].append(values)
            STATE.setdefault('probe_work',[]).append({'operation':'light_native_sample','seconds':time.monotonic()-begin,'utc':utc()})
            if values['session_handle']!=0 and values['xr_enabled'] is True and not (OUT/'native_identity_ready.json').exists():
                write('native_identity_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                write('enabled_graph_actual_session.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
            eligible=(values['display_enabled'] is True and values['head'] is not None and values['head']['validity_flags']!=0 and status['output_confirmed'] is True and all(status[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and (OUT/'meta_device_identity.json').exists() and json.loads((OUT/'meta_device_identity.json').read_text()).get('verified') is True)
            if eligible and not phases and now-activation<100:
                phase_boundary('baseline',values)
            if phases and ready!=phases[-1] and all((OUT/(phases[-1]+'_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
                ready=phases[-1]
                write('head_'+ready+'_ready.json',{'run_id':RUN,'phase':ready,'native':phase_data[ready]['native'],'elapsed':time.monotonic()-activation,'utc':utc(),'next_action':'verified rotation' if ready=='baseline' else ('verified translation' if ready=='rotation' else 'none; stop'), 'remaining_budget_seconds':120-(time.monotonic()-activation)})
                if ready=='translation':break
            nextphase='rotation' if ready=='baseline' else ('translation' if ready=='rotation' else None)
            marker=OUT/('head_'+str(nextphase)+'_completed.json')
            if eligible and nextphase is not None and marker.exists() and nextphase not in phases and now-activation<100:
                ack=json.loads(marker.read_text());check('root_verified_input_'+nextphase,ack.get('phase')==nextphase and ack.get('input_verified') is True,ack)
                values['root_input_marker']=ack
                previous=phase_data['baseline']['native']['head']['matrix'];current=values['head']['matrix']
                changed=current!=previous
                check('actual_public_head_pose_changed_'+nextphase,changed,{'baseline':previous,'current':current,'validity_flags':values['head']['validity_flags'],'interpretation':'finite ordinary public device pose; input mode/view effect independently reviewed'})
                phase_boundary(nextphase,values)
            next_sample=now+1.0
        STATE['head_sequence_complete']=phases==['baseline','rotation','translation'] and ready=='translation'
        if not STATE['head_sequence_complete']:
            STATE['head_incomplete']={'classification':'NOT_EXECUTED_OR_PARTIAL_INTERVENTION_REQUIRED','phases':phases,'external_stop':(OUT/'external_stop.json').exists(),'budget_elapsed':time.monotonic()-activation}
            raise AssertionError('head_phases_missing_actual_verified_input_or_output')
'''
    new=new[:start]+loop+new[end:]
    new=new.replace("if STATE['active_end_elapsed']>50:raise AssertionError('bounded_active50')","if STATE['active_end_elapsed']>120:raise AssertionError('bounded_active120')")
    new=new.replace("if not all((OUT/(eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):raise AssertionError('both_eye_png_files')","if not all((OUT/(phase+'_'+eye+'.png')).is_file() for phase in ('baseline','rotation','translation') for eye in ('hmdLeft','hmdRight')):raise AssertionError('three_both_eye_png_pairs')")
    new=new.replace("'NATIVE_SMOKE_PASS_PENDING_META_VISUAL_AND_REMAINING_ACCEPTANCE'","'HEAD_OBSERVATIONS_COLLECTED_PENDING_IMAGE_UI_REVIEW_AND_REMAINING_ACCEPTANCE'")
    (DEST/'meta_visible_probe.py').write_text(new,encoding='utf-8')
    wrapper=(BASE/'run_meta_visible.py').read_text().replace("HERE/'tier1_initial_view_pin1_summary.json'","HERE.parent/'candidate_initial_view_acceptance_1/tier1_initial_view_pin1_summary.json'")
    query_start=wrapper.index("            if layer_thread is None and")
    query_end=wrapper.index("            evidence_path=",query_start)
    wrapper=wrapper[:query_start]+wrapper[query_end:]
    (DEST/'run_meta_visible.py').write_text(wrapper,encoding='utf-8')
    for name,prior,current in [('probe',old,new),('wrapper',(BASE/'run_meta_visible.py').read_text(),wrapper)]:
        (DEST/(name+'.diff')).write_text(''.join(difflib.unified_diff(prior.splitlines(True),current.splitlines(True),fromfile='preserved_candidate_smoke_'+name,tofile='head_'+name)),encoding='utf-8')
    for p in DEST.glob('*.py'):ast.parse(p.read_text())
    assert 'schedule_teleport' not in new and 'set_stage_anchor' not in new
    hashes={p.name:sha(p) for p in DEST.glob('*.py')}
    (DEST/'preparation_checkpoint.json').write_text(json.dumps({'ast':'PASS','no_native_execution':True,'hashes':hashes,'budget_seconds':120,'scheduling_cutoff_seconds':110,'last_capture_admission_seconds':100,'samples_max':120,'interval_seconds':1,'source_guards':'before + baseline/rotation/translation boundaries + after; unchanged strict comparator','no_qa_teleport_or_anchor_setters':True,'candidate_unchanged':True},indent=2))
    print(json.dumps(hashes))
if __name__=='__main__':main()
