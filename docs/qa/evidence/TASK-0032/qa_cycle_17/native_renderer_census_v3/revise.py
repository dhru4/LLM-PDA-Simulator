import ast,difflib,hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;OLD=H.with_name('native_renderer_census_v2')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert sha(OLD/'freeze.json')=='d8120b161986032e91874b4a3b8a09221d82c6af3698b6b93d4bcb41618f3246'
for name,h in read(OLD/'freeze.json')['files'].items():assert sha(OLD/name)==h
native=(OLD/'native_lifetime.py').read_text().replace('from census import census,empty_structural_roots','from census import census,empty_structural_roots,no_prefetch_binding')
a=native.index('            binding_prim=');b=native.index('        except Exception as error:',a)
native=native[:a]+'''            binding=no_prefetch_binding(lambda p:RtUsd.Stage.Attach(stage_id).GetPrimAtPath(RtSdf.Path(p),False),namespace,system_path)
            check('native_no_prefetch_lookup_binding',True,binding)
            save('native_binding.json',binding)
'''+native[b:]
native=native.replace("'empty_structural_bases_only':empty(dropped),'operations':control.operations,", "'empty_structural_bases_only':empty(dropped),'operations':control.operations,\n            'retained_type_counts':{backend:dropped[backend]['type_counts'] for backend in ('usd','fabric')},\n            'interpretation':'EMPTY_STRUCTURAL_BASES_ONLY' if empty(dropped) else 'UNKNOWN_RETAINED_OWNED_SUBTREE',")
native=native.replace("        check('same_service_no_trial'", "        check('empty_structural_bases_only',empty(dropped),{'type_counts':{backend:dropped[backend]['type_counts'] for backend in ('usd','fabric')},'scope':'sampled owned subtree only; no resource-wide PASS'})\n        check('same_service_no_trial'",1)
(H/'native_lifetime.py').write_text(native,encoding='utf-8')
recipe=read(OLD/'recipe.json');recipe['schema']='task32_native_renderer_census_v3';recipe['proposed_output']=recipe['proposed_output'].replace('_v2','_v3')
recipe['launch']['argv_template']=[x.replace('CENSUS_V2','CENSUS_V3') for x in recipe['launch']['argv_template']]
recipe['sequence'][2]='Named real GetPrimAtPath(path,False) prerequisite records both owned root presence booleans; GetChildren(False) is exercised on valid owned roots only, otherwise SKIPPED_NOT_NEEDED_ABSENT_ROOT. No default-prefetch fallback. Visible allocated baseline, one release, HELD/DROPPED with complete128prim/depth8 census and shared30s/300updates unchanged.'
recipe['interpretation']+=' Full sampled outcome requires comparison.empty_structural_bases_only, not merely no_owned_drawable. Any retained Material/Shader/OTHER or other nonempty subtree is recorded with type counts and UNKNOWN; no resource-wide PASS.'
recipe['tests']['focused_census_cases']=11
save('recipe.json',recipe)
for p in H.glob('*.py'):ast.parse(p.read_text())
save('preparation_verification.json',{'v2_freeze_exact':True,'all_v2_frozen_files_exact':True,'delta':'absent no-prefetch roots are valid; nonempty nondrawable trees remain UNKNOWN','native_executed':False,'profile':recipe['current_profile']})
(H/'scoped.diff').write_text(''.join(''.join(difflib.unified_diff((OLD/n).read_text().splitlines(True),(H/n).read_text().splitlines(True),fromfile='v2/'+n,tofile='v3/'+n)) for n in ('native_lifetime.py','census.py','test_census.py','recipe.json')),encoding='utf-8')
files=list(read(OLD/'freeze.json')['files'])
save('freeze.json',{'schema':'task32_native_renderer_census_freeze_v3','files':{p:sha(H/p) for p in files},'runtime_authorized':False})
print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'files':len(files)}))
