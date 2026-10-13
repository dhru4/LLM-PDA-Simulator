import ast,difflib,hashlib,importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;OLD=H.with_name('native_renderer_lifetime_v1');R=H.parents[5];E=H.parents[1]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
native=(OLD/'native_lifetime.py').read_text().replace('from lifetime import OwnedControl,Budget,query_bool,absent','from lifetime import OwnedControl,Budget\nfrom census import census,empty_structural_roots')
native=native.replace("namespace='/LLMPDA_QA_RendererLifetime_'+uuid.uuid4().hex","namespace='/LLMPDA_QA_RendererLifetime_'+uuid.uuid4().hex;system_path=namespace")
native=native.replace("'usd':query_bool(lambda:stage.GetPrimAtPath(namespace)),\n            'fabric':query_bool(lambda:RtUsd.Stage.Attach(stage_id).GetPrimAtPath(RtSdf.Path(namespace))),", "'usd':census(lambda p:stage.GetPrimAtPath(p),namespace,system_path),\n            'fabric':census(lambda p:RtUsd.Stage.Attach(stage_id).GetPrimAtPath(RtSdf.Path(p),False),namespace,system_path,fabric=True),")
native=native.replace("check('namespace_contract',control.view.system_path==namespace or control.view.system_path.startswith(namespace+'/'))", "system_path=control.view.system_path\n            check('namespace_contract',type(system_path) is str and (system_path==namespace or system_path.startswith(namespace+'/')))")
native=native.replace("created=snapshot('VISIBLE_ALLOCATED');check('visible_geometry_allocated',created['usd']['present'] is True or created['fabric']['present'] is True,created)", """# Named native binding prerequisite; public false overloads, no fallback.
        try:
            binding_prim=RtUsd.Stage.Attach(stage_id).GetPrimAtPath(RtSdf.Path(system_path),False)
            check('native_no_prefetch_owned_prim_valid',bool(binding_prim))
            binding_children=binding_prim.GetChildren(False)
            binding_children=None;binding_prim=None
            check('native_no_prefetch_binding',True,{'GetPrimAtPath_false':True,'GetChildren_false':True})
        except Exception as error:
            save('native_binding_failure.json',{'error_name':type(error).__name__,'fallback_used':False})
            raise
        created=snapshot('VISIBLE_ALLOCATED')
        check('initial_census_complete',created['usd']['complete'] and created['fabric']['complete'],created)
        check('visible_owned_drawable_allocated',any(n['drawable'] for backend in ('usd','fabric') for n in created[backend]['nodes']),created)""")
native=native.replace("control.release_once();save('release_operations.json',control.operations);snapshot('HELD_IMMEDIATE',release_budget)","control.release_once();save('release_operations.json',control.operations)")
native=native.replace("control.drop();snapshot('DROPPED_IMMEDIATE',release_budget)","check('held_census_complete',held['usd']['complete'] and held['fabric']['complete'],held)\n        control.drop()")
begin=native.index('        while not absent(dropped)')
end=native.index("        check('same_service_no_trial'",begin)
native=native[:begin]+"""        check('dropped_census_complete',dropped['usd']['complete'] and dropped['fabric']['complete'],dropped)
        empty=lambda row:empty_structural_roots(row['usd']) and empty_structural_roots(row['fabric']) and not row['weak_view_alive']
        if not empty(dropped):
            # No repeated census/prefetch: use remaining shared public update budget once.
            while release_budget.remaining()>0.25 and release_budget.updates<300:await update(release_budget)
            dropped=snapshot('DROPPED_FINAL_BOUND',release_budget)
        save('comparison.json',{'held':held,'dropped':dropped,'complete':dropped['usd']['complete'] and dropped['fabric']['complete'],
            'empty_structural_bases_only':empty(dropped),'operations':control.operations,
            'scope':'owned base/system subtree only; no-prefetch; no original WarningView private operands or resource-wide claim'})
        check('all_public_release_calls_succeeded',all(x['success'] for x in control.operations),control.operations)
        check('final_dropped_census_complete',dropped['usd']['complete'] and dropped['fabric']['complete'],dropped)
        check('dropped_wrapper_expired',not dropped['weak_view_alive'],dropped)
        check('no_owned_drawable_remains',not any(n['drawable'] for backend in ('usd','fabric') for n in dropped[backend]['nodes']),dropped)
"""+native[end:]
native=native.replace("check('final_namespace_and_wrapper_absent',absent(final),final)","check('cleanup_census_complete',final['usd']['complete'] and final['fabric']['complete'],final)\n                check('cleanup_wrapper_expired',not final['weak_view_alive'],final)")
(H/'native_lifetime.py').write_text(native,encoding='utf-8')
supervisor=(OLD/'supervisor.py').read_text().replace('VISIBLE_HELD_DROPPED','VISIBLE_NO_PREFETCH_CENSUS').replace("'renderer_lifetime_'","'renderer_census_'")
(H/'supervisor.py').write_text(supervisor,encoding='utf-8');(H/'bootstrap.py').write_bytes((OLD/'bootstrap.py').read_bytes())
for p in H.glob('*.py'):ast.parse(p.read_text())
spec=importlib.util.spec_from_file_location('census_supervisor',H/'supervisor.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
assert len(s.source_facts())==54
profile=s.safe_profile_snapshot();assert profile['raw_sha256']=='81e1cc65352e3ff13626091c6ddc0a7da1e3624e01acf482a7848b52ed705c42'
assert all(not v['present'] and v['valid_type'] for v in profile['allowlisted_settings'].values())
recipe=read(OLD/'recipe.json');recipe.update(schema='task32_native_renderer_census_v2',status='FROZEN_PENDING_ROOT_RUNTIME_ADMISSION',current_profile=profile,proposed_output='D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/qa_cycle_17_native_renderer_census_v2')
recipe['static_read_pins']['docs/qa/evidence/TASK-0032/research/native_renderer_base_contract_review_20261010.md']='844b07bea7479e9c1254afd9947472c156f8f8b5bef4e8dd24b60a0f9bf71f12'
usdrt=s.KIT/'extscache/usdrt.scenegraph-7.6.3+00c488ae.wx64.r.cp312'
found=list(usdrt.rglob('_Usd.pyi'));assert len(found)==1
recipe['static_read_pins'][str(found[0])]='825b1239a123cacf96a0020fc06f50f01d9c0ef6f65bc68f3288d18a81b2415f'
for name,h in recipe['static_read_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==h,name
recipe['launch']['argv_template']=[x.replace('<FROZEN_LIFETIME_V1>','<FROZEN_CENSUS_V2>') for x in recipe['launch']['argv_template']]
recipe['sequence'][2]='Named real binding prerequisite Stage.GetPrimAtPath(owned_system_path,False) and valid owned Prim.GetChildren(False), no fallback. One visible allocated baseline census, public release once, HELD and DROPPED census under shared30s/300updates; at most one final bounded settle census if not empty. Complete128uniqueprims perbackend across both roots/depth8; fail UNKNOWN on bounds/path/query errors.'
recipe['sequence'][3]='Census only owned custom_base and system_path prefixes; USD GetAllChildren and fresh Fabric GetPrimAtPath(path,False)/GetChildren(False). Record base type/drawableattributes, finite typecounts and complete descendants, no attribute values/textures/URIs. Current/captured stage identity/root/weakref unchanged proof. No strong renderer aliases.'
recipe['sequence'][4]='Independent final cleanup preserves failed acquisition: public Meta stop, final bounded census, live on_shutdown/status-zero, managed disable/global/core and stage close unsaved/natural exit. No base deletion, private access, guard relaxation or source edits.'
recipe['interpretation']='Complete non-drawable zero-descendant bases establish empty structural containers only at sampled boundaries, not intended retention/global resources/original claim safety. Retained owned drawables support only a scoped candidate requiring Root review before implementation. No-prefetch eliminates previous possible Fabric population observer effect.'
recipe['bounds'].update(census_unique_prims_per_backend=128,census_depth_from_owned_base=8)
recipe['tests']={'focused_census_cases':8,'log':'census_tests.log','native_binding_test':'NOT_EXECUTED until admitted child; no Python mock substitute','prior_owner_release_fixture7':'unchanged lifetime.py byte-exact; retained eligible','no_production_suites_repeated':True}
save('recipe.json',recipe)
assert sha(H/'lifetime.py')==sha(OLD/'lifetime.py')
base=E/'qa_cycle_17_native_renderer_lifetime_v1';assert sha(base/'sealed_hashes.json')=='8032e7dea1ff0578e9fe3032481f29049381db58690610accddc4bf755f993d4'
for name,h in read(base/'sealed_hashes.json').items():assert sha(base/name)==h
save('preparation_verification.json',{'source54_exact':True,'prior_control31_exact':True,'profile':profile,'static_pins':len(recipe['static_read_pins']),'native_executed':False})
(H/'scoped.diff').write_text(''.join(''.join(difflib.unified_diff((OLD/name).read_text().splitlines(True),(H/name).read_text().splitlines(True),fromfile='v1/'+name,tofile='v2/'+name)) for name in ('native_lifetime.py','supervisor.py','recipe.json')),encoding='utf-8')
files=['native_lifetime.py','lifetime.py','census.py','test_census.py','supervisor.py','bootstrap.py','preflight.py','package_manifest.json','recipe.json','preparation_verification.json','scoped.diff','census_tests.log']
if (H/'census_tests.log').exists():
 save('freeze.json',{'schema':'task32_native_renderer_census_freeze_v2','files':{p:sha(H/p) for p in files},'runtime_authorized':False})
 print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'files':len(files),'static_pins':len(recipe['static_read_pins']),'profile':profile['raw_sha256']}))
