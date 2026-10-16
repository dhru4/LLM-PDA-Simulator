"""Two precise observer corrections requested by Root; preparation only."""
from pathlib import Path
import ast,json,difflib,hashlib
HERE=Path(__file__).resolve().parent
old=(HERE/'desktop_smoke_probe_owner_r4.py').read_text(encoding='utf-8')
new=old.replace('def viewport_observation():','def viewport_observation(stage):',1)
new=new.replace("        return {'status':'OBSERVED','render_product_path':str(viewport.render_product_path),\n                'resolution':list(viewport.resolution),'full_resolution':list(viewport.full_resolution)}", """        product=str(viewport.render_product_path)
        resolution=list(viewport.resolution);full_resolution=list(viewport.full_resolution)
        same_stage=viewport.stage==stage and viewport.usd_context.get_stage()==stage
        same_context=viewport.usd_context==USD
        positive_dimensions=all(type(v) is int and v>0 for v in resolution+full_resolution) and len(resolution)==2 and len(full_resolution)==2
        return {'status':'OBSERVED','render_product_path':product,'resolution':resolution,'full_resolution':full_resolution,
                'same_stage':same_stage,'same_context':same_context,'context_name':viewport.usd_context_name,
                'owned_exact_presentation':product==DESKTOP_PRESENTATION_ATTRIBUTE.rsplit('.',1)[0] and same_stage and same_context and positive_dimensions}""")
new=new.replace("'viewport':viewport_observation()","'viewport':viewport_observation(stage)")
new=new.replace("    keys=('edit_target','root','authored_local','iso')", "    check('public_viewport_owns_presentation_'+label,after['desktop_presentation']['viewport'].get('owned_exact_presentation') is True,after['desktop_presentation'])\n    keys=('edit_target','root','authored_local','iso')",1)
needle="        initial,old=source(stage,'opened_paused')"
new=new.replace(needle,needle+"\n        check('public_viewport_owns_startup_presentation',initial['desktop_presentation']['viewport'].get('owned_exact_presentation') is True,initial['desktop_presentation'])",1)
ast.parse(new);(HERE/'desktop_smoke_probe_owner_r5.py').write_text(new,encoding='utf-8')
wo=(HERE/'run_desktop_smoke_owner_r7.py').read_text(encoding='utf-8')
w=wo.replace("HERE/'desktop_smoke_probe_owner_r4.py'","HERE/'desktop_smoke_probe_owner_r5.py'")
w=w.replace("ids=[r['ProcessId'] for r in remaining]", "ids=[identity[0] for identity in identities_for_deadline]\n                identity_by_pid={r['ProcessId']:(r['CreationDate'],r['ExecutablePath']) for r in rows}\n                identity_discrimination=[{'pid':identity[0],'expected_birth':identity[1],'expected_executable':identity[2],'current':identity_by_pid.get(identity[0]),'classification':'same_owned_birth' if identity_by_pid.get(identity[0])==(identity[1],identity[2]) else ('PID_REUSED' if identity[0] in identity_by_pid else 'ABSENT')} for identity in identities_for_deadline]")
w=w.replace("sample={'quit_elapsed_seconds':now-quit_request['monotonic'],'observed_monotonic':now,'actual_poll':proc.poll(),'remaining_owned':remaining,'owned_endpoints':endpoints}", """completion=time.monotonic()
                possible_owned_endpoints=[e for e in endpoints if identity_by_pid.get(e['OwningProcess'])==next((identity[1:] for identity in identities_for_deadline if identity[0]==e['OwningProcess']),None)]
                ambiguous_endpoints=[e for e in endpoints if e['OwningProcess'] not in identity_by_pid]
                sample={'quit_elapsed_seconds':completion-quit_request['monotonic'],'sample_begin_monotonic':now,'post_endpoint_query_monotonic':completion,'actual_poll':proc.poll(),'remaining_owned':remaining,'queried_all_observed_owned_ids':ids,'identity_discrimination':identity_discrimination,'all_queried_endpoint_rows':endpoints,'owned_endpoints':possible_owned_endpoints,'ambiguous_endpoints':ambiguous_endpoints}""")
w=w.replace("not remaining and not endpoints and time.monotonic()<=deadline", "not remaining and not possible_owned_endpoints and not ambiguous_endpoints and completion<=deadline")
ast.parse(w);(HERE/'run_desktop_smoke_owner_r8.py').write_text(w,encoding='utf-8')
for name,before,after in [('desktop_smoke_probe_owner_r5.py',old,new),('run_desktop_smoke_owner_r8.py',wo,w)]:
    (HERE/(name+'.diff')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='preserved',tofile=name)),encoding='utf-8')
facts={'status':'READY_NO_LAUNCH_YET','probe':'desktop_smoke_probe_owner_r5.py','probe_sha256':hashlib.sha256(new.encode()).hexdigest(),'wrapper':'run_desktop_smoke_owner_r8.py','wrapper_sha256':hashlib.sha256(w.encode()).hexdigest(),'viewport':'successful exact product/current stage/current context/positive integer live and full dimensions required; NOT_CAPTURED does not apply exception','endpoint':'all observed owned IDs queried, birth/path discrimination plus post-query completion within original quit+30; ambiguous endpoint cannot PASS','source':'same frozen candidate141/379 reused only for QA helper changes, fresh source hash admission before launch','scope':'bounded desktop basic; then approved Meta color diagnostic, final scientific acceptance still pending'}
(HERE/'owner_observer_corrections_ready.json').write_text(json.dumps(facts,indent=2),encoding='utf-8');print(json.dumps(facts))
