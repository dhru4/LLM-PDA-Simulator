"""Owner-approved presentation-only comparison and original cleanup deadline."""
from pathlib import Path
import ast,difflib,json,hashlib
HERE=Path(__file__).resolve().parent
old=(HERE/'desktop_smoke_probe_qa1_r3.py').read_text(encoding='utf-8')
new=old.replace('import asyncio,hashlib,json,sys,time,traceback,difflib','import asyncio,hashlib,json,sys,time,traceback,difflib,re')
helpers='''DESKTOP_PRESENTATION_ATTRIBUTE='/Render/OmniverseKit/HydraTextures/omni_kit_widget_viewport_ViewportTexture_0.resolution'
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
        m=re.fullmatch(r'(\\s*uniform int2 resolution = )\\(-?\\d+, -?\\d+\\)(\\r?\\n?)',lines[i])
        if m:matched.append(i);lines[i]=m.group(1)+'<OWNER_DESKTOP_PRESENTATION_ONLY>'+m.group(2)
    if len(matched)!=1:raise RuntimeError('QA_TEST_ERROR: exact presentation resolution line ambiguous')
    return ''.join(lines)
def viewport_observation():
    try:
        from omni.kit.viewport.utility import get_active_viewport
        viewport=get_active_viewport()
        if viewport is None:return {'status':'NOT_CAPTURED','reason':'No public active viewport'}
        return {'status':'OBSERVED','render_product_path':str(viewport.render_product_path),
                'resolution':list(viewport.resolution),'full_resolution':list(viewport.full_resolution)}
    except Exception as exc:return {'status':'NOT_CAPTURED','type':type(exc).__name__,'reason':str(exc)}

'''
new=new.replace('def source(stage,label):',helpers+'def source(stage,label):',1)
new=new.replace("'iso':{'composed':iso.Get()", "'desktop_presentation':{'attribute':DESKTOP_PRESENTATION_ATTRIBUTE,'composed':list(stage.GetAttributeAtPath(DESKTOP_PRESENTATION_ATTRIBUTE).Get()),'viewport':viewport_observation()},\n           'iso':{'composed':iso.Get()",1)
new=new.replace("    keys=('layers','edit_target','root','authored_local','iso')\n    passed=all(before[k]==after[k] for k in keys) and after['disk']['ok'] and after['loaded']['closure_agrees']", """    keys=('edit_target','root','authored_local','iso')
    source_texts_agree=set(old)==set(new) and all(comparison_copy(old[p])==comparison_copy(new[p]) if Path(p)==SCENE else old[p]==new[p] for p in old)
    passed=source_texts_agree and all(before[k]==after[k] for k in keys) and after['disk']['ok'] and after['loaded']['closure_agrees']
    if old!=new:
        raw=[]
        for p in sorted(set(old)|set(new)):raw.extend(difflib.unified_diff(old.get(p,'').splitlines(True),new.get(p,'').splitlines(True),fromfile='before/'+p,tofile=label+'/'+p))
        (OUT/('source_raw_'+label+'.diff')).write_text(''.join(raw),encoding='utf-8')
    write('desktop_presentation_'+label+'.json',{'before':before['desktop_presentation'],'after':after['desktop_presentation'],'owner_scope':'only exact desktop presentation attribute; all other serialized bytes/scientific/ISO state exact; no XR exemption'})""",1)
new=new.replace("check('loaded_root_matches_disk_canonical',old[str(SCENE.resolve())]==disk_text,{'disk_canonical':hashlib.sha256(disk_text.encode()).hexdigest(),'loaded':initial['layers'][str(SCENE.resolve())]})", "check('loaded_root_other_than_owner_desktop_presentation_matches_disk_canonical',comparison_copy(old[str(SCENE.resolve())])==comparison_copy(disk_text),{'disk_canonical':hashlib.sha256(disk_text.encode()).hexdigest(),'loaded':initial['layers'][str(SCENE.resolve())],'presentation':initial['desktop_presentation'],'raw_equal':old[str(SCENE.resolve())]==disk_text})")
new=new.replace("expected={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']}","expected_by_id={p['id']:p for p in provenance['resolved_packages']}")
new=new.replace("        if name in expected:\n            package=expected[name];row['scope']='frozen214_receipt'", "        if package_id in expected_by_id:\n            package=expected_by_id[package_id];row['scope']='frozen214_receipt'")
ast.parse(new);(HERE/'desktop_smoke_probe_owner_r4.py').write_text(new,encoding='utf-8')
wrapper_old=(HERE/'run_desktop_smoke_profile1_r6.py').read_text(encoding='utf-8')
wrapper=wrapper_old.replace("HERE/'desktop_smoke_probe_qa1_r3.py'","HERE/'desktop_smoke_probe_owner_r4.py'")
needle="        rows=inventory();write(out/'processes_after.json',rows)\n        identities="
replacement="""        rows=inventory()
        identities_for_deadline={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in wrapper['process_history']}
        quit_request=None
        if (out/'native_evidence.json').exists():quit_request=json.loads((out/'native_evidence.json').read_text()).get('app_quit_request')
        wrapper['owned_shutdown_samples']=[]
        if quit_request:
            deadline=quit_request['monotonic']+30
            while True:
                now=time.monotonic()
                remaining=[r for r in rows if (r['ProcessId'],r['CreationDate'],r['ExecutablePath']) in identities_for_deadline]
                ids=[r['ProcessId'] for r in remaining]
                code='$taskOwnedIds=@('+','.join(str(v) for v in ids)+'); @(Get-NetTCPConnection -ErrorAction SilentlyContinue | Where-Object {$_.OwningProcess -in $taskOwnedIds}) | Select-Object LocalAddress,LocalPort,State,OwningProcess | ConvertTo-Json -Depth 3 -Compress'
                endpoint_proc=subprocess.run(['powershell','-NoProfile','-Command',code],capture_output=True,text=True,timeout=5)
                if endpoint_proc.returncode:raise RuntimeError('QA_TEST_ERROR owned endpoint observation: '+endpoint_proc.stderr)
                endpoints=json.loads(endpoint_proc.stdout) if endpoint_proc.stdout.strip() else []
                if isinstance(endpoints,dict):endpoints=[endpoints]
                sample={'quit_elapsed_seconds':now-quit_request['monotonic'],'observed_monotonic':now,'actual_poll':proc.poll(),'remaining_owned':remaining,'owned_endpoints':endpoints}
                wrapper['owned_shutdown_samples'].append(sample);write(out/'wrapper.json',wrapper)
                wrapper['all_owned_absent_within_30s']=not remaining and not endpoints and time.monotonic()<=deadline
                if wrapper['all_owned_absent_within_30s'] or time.monotonic()>=deadline:break
                time.sleep(min(.5,max(0,deadline-time.monotonic())))
                rows=inventory()
        else:
            wrapper['all_owned_absent_within_30s']=False
            wrapper['shutdown_deadline_observation']='NOT_CAPTURED: no native quit request'
        write(out/'processes_after.json',rows)
        identities="""
assert wrapper.count(needle)==1
wrapper=wrapper.replace(needle,replacement,1).replace("and wrapper['shared_profile_rows_match'] else 1", "and wrapper['shared_profile_rows_match'] and wrapper['all_owned_absent_within_30s'] else 1")
ast.parse(wrapper);(HERE/'run_desktop_smoke_owner_r7.py').write_text(wrapper,encoding='utf-8')
for name,before,after in [('desktop_smoke_probe_owner_r4.py',old,new),('run_desktop_smoke_owner_r7.py',wrapper_old,wrapper)]:
    (HERE/(name+'.diff')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='preserved',tofile=name)),encoding='utf-8')
(HERE/'owner_visible_diagnostic_plan.json').write_text(json.dumps({'authority':'Root owner explicit viewport-resolution nonblocking and early-visible Meta diagnostic steering, same3/3','desktop_probe':'desktop_smoke_probe_owner_r4.py','desktop_wrapper':'run_desktop_smoke_owner_r7.py','desktop_startup_pause_reopen_only_attribute':'/Render/OmniverseKit/HydraTextures/omni_kit_widget_viewport_ViewportTexture_0.resolution','comparison':'Only copy strings; no stage/layer/import/save/settings write; raw values/diffs retained. All other serialized root, ISO, ego/camera, edit target, source disk/closure exact.','public_viewport_fields':'render_product_path/resolution/full_resolution readonly, errors explicit','xr_source_guard':'strict full equality; no presentation exception applies during XR','owned_shutdown_deadline':'original native quit_request.monotonic+30; every exact observed birth and endpoint sample, actual poll recorded; absence after deadline never PASS','graph_correction':'map exact captured package_id rather than first-hyphen name; loop-default was receipt member, original six-extra classification retained','after_desktop_pass':'one default visible Meta output diagnostic, native50s, actualdisplayTrue only hmdLeft/right one pair+10s30fps compositor MP4 correlated runtime/layer; full regressions still pending before acceptance','before_launch':'fresh source hash admission and prior exact owned absence; reuse completed141/379 since only QA helpers changed','syntax_ast':2,'executed':'NOT_YET'},indent=2),encoding='utf-8')
