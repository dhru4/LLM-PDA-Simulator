"""Prepare isolated diagnostic QA helpers; no runtime or test execution."""
from pathlib import Path
import json, hashlib, shutil, difflib
R=Path(__file__).resolve().parents[6]
E=R/'docs/qa/evidence/TASK-0032'
OLD=E/'qa_cycle_18/reentry_v1'; OUT=E/'qa_cycle_18/reentry_diagnostic_v2'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v): p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
CP='implementation/repair_17/sdk_factory_diagnostic/checkpoint-after.json'
CPHASH='b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8'
APPROVAL='orchestrator/reentry_diagnostic_hash_expectation_approval_20261011.json'
AHASH='a163c6d2e139ba3d537952d34f8dd5f0d8a16c44aa8897abfb305e15de8bb3f6'
DELTA={
 'clients/xr_participant/app.js':'926b01f50c6634c75c7b9ce6585999252d7d61a12d0701eee65eb68fa1730cfe',
 'clients/xr_participant/media.js':'fccb2e16a96bab448783ef30bbadf4a80a58b81257c8143f748dd51f3f1393c5',
 'clients/xr_participant/tests/app.test.mjs':'c7ac0291e23ba48afed571a4fa8396143a7d7fc5fd6fb9713c878e513ce9cf7d',
 'clients/xr_participant/tests/media.test.mjs':'e70a1dce72427fe146c268954ff5b7055f2b49d0fc5f8a5926fd10148e7eaaca',
 'clients/xr_participant/tests/security.test.mjs':'e65d6a952948a0a71352d7f1d17a9632faa2c5eec4a70ceafd69d08b84732393',
 'tests/test_xr_interface_composition.py':'c0f865c1a93a137d20403567ccfbd642b551a9181cb05a76d6342151af0e7121'}
assert sha(E/CP)==CPHASH and sha(E/APPROVAL)==AHASH
assert not OUT.exists();OUT.mkdir()
names=['bootstrap.py','browser_steps.md','cleanup_steps.py','console_capture.mjs','native_observer.py','observation.py','package_manifest.json','preflight.py','publication.py','residual_observation.py','supervisor.py','test_cleanup_steps.py','test_console_capture.mjs']
for name in names: shutil.copyfile(OLD/name,OUT/name)
utility='''"""Import-only exact approved six-path diagnostic delta; no historical main execution."""
from pathlib import Path
import importlib.util
E=Path(__file__).resolve().parents[2]
ROOT=E.parents[3]
spec=importlib.util.spec_from_file_location('_historical_qa_snapshot',E/'qa_cycle_17/source_expectations_v17.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
sha=base.sha;read=base.read;facts=base.facts;preservation=base.preservation
WS=base.WS;PYTHON=base.PYTHON;NODE=base.NODE
ANCHOR=base.ANCHOR;EXPECTED=base.EXPECTED;WARNING_ANCHOR=base.WARNING_ANCHOR;WARNING_EXPECTED=base.WARNING_EXPECTED
CHECKPOINT=E/CP
CHECKPOINT_SHA=CPHASH
def snapshot():
 assert sha(E/APPROVAL)==AHASH
 assert sha(base.CHECKPOINT)==base.CHECKPOINT_SHA
 assert sha(CHECKPOINT)==CHECKPOINT_SHA
 old=read(base.CHECKPOINT)['files'];new=read(CHECKPOINT)['files']
 assert len(old)==len(new)==54 and set(old)==set(new)
 assert {p:new[p]['sha256'] for p in old if old[p]['sha256']!=new[p]['sha256']}==DELTA
 assert read(E/APPROVAL)['literal_overrides']=={p:h for p,h in DELTA.items() if p.startswith('clients/')}
 current={p:sha(ROOT/p) for p in new}
 return {'count':54,'sha256':current,'mismatches':[p for p in new if current[p]!=new[p]['sha256']], 'approved_delta':DELTA,'unchanged':48,'checkpoint_sha256':CHECKPOINT_SHA}
'''
constants='CP='+repr(CP)+'\nCPHASH='+repr(CPHASH)+'\nAPPROVAL='+repr(APPROVAL)+'\nAHASH='+repr(AHASH)+'\nDELTA='+repr(DELTA)+'\n'
utility=utility.replace('CHECKPOINT=E/CP',constants+'CHECKPOINT=E/CP')
(OUT/'source_expectations_diag.py').write_text(utility,encoding='utf-8')
p=OUT/'supervisor.py';p.write_text(p.read_text().replace('import source_expectations_v17 as o','import source_expectations_diag as o'),encoding='utf-8')
for name in ('console_capture.mjs','test_console_capture.mjs'):
 p=OUT/name;p.write_text(p.read_text().replace('/qa_cycle_18_reentry_v1','/qa_cycle_18_reentry_diagnostic_v2'),encoding='utf-8')
app=(R/'clients/xr_participant/app.js').read_text();start=app.index('export function developmentDiagnostics(');end=app.index('\nasync function mount()',start)
schema=app[start:end].replace('export function developmentDiagnostics(','export function finiteSchema(',1)
assert schema.count('console.info(line);')==1
schema=schema.replace('console.info(line);','return line;')
(OUT/'diagnostic_schema.mjs').write_text('// Exact production sink extraction; only name and output-return adapted for QA sanitization.\n'+schema+'\n',encoding='utf-8')
save(OUT/'schema_provenance.json',{'source':'clients/xr_participant/app.js','source_sha256':DELTA['clients/xr_participant/app.js'],'checkpoint_sha256':CPHASH,'transform':['developmentDiagnostics export renamed finiteSchema','console.info(line) replaced with return line'],'schema_sha256':sha(OUT/'diagnostic_schema.mjs'),'not_page_execution':True})
p=OUT/'test_console_capture.mjs';p.write_text(p.read_text()+'''
test('factory record accepts exactly finite two-field schema under XRView prefix',()=>{for(const code of ['RENDERER_INIT','OTHER']){const r={kind:'sdk_factory',error_code:code};assert.deepEqual(sanitize(entry(r)).record,r);assert.equal(sanitize(entry(r,'XRControl outcome ')),null);}});
test('factory unknown code, extra field, missing field and wrong kind fail closed',()=>{for(const r of [{kind:'sdk_factory',error_code:'Error'},{kind:'sdk_factory',error_code:'OTHER',message:'private'},{kind:'sdk_factory'},{kind:'other',error_code:'OTHER'}])assert.equal(sanitize(entry(r)),null);});
test('factory sink never invokes accessor or toJSON and disabled sink stays absent',async()=>{const {finiteSchema}=await import('./diagnostic_schema.mjs');let reads=0;const r={kind:'sdk_factory'};Object.defineProperty(r,'error_code',{enumerable:true,get(){reads++;throw Error('never');}});assert.equal(finiteSchema(true)(r),undefined);assert.equal(reads,0);assert.equal(finiteSchema(false),undefined);assert.equal(finiteSchema(true)({kind:'sdk_factory',error_code:'OTHER',toJSON(){reads++;}}),undefined);assert.equal(reads,0);});
''',encoding='utf-8')
p=OUT/'browser_steps.md';p.write_text(p.read_text().replace('Gate28','Gate29')+'\nThe additive sdk_factory record is exactly kind/error_code with RENDERER_INIT or OTHER. Preserve the separate legacy five-field record. No arbitrary SDK text, error getters or extra fields are retained; no behavioral repair is claimed.\n',encoding='utf-8')
recipe=read(OLD/'recipe.json');recipe.update(schema='task32_reentry_diagnostic_v2',status='DRAFT_TIER1_PENDING_ROOT_RUNTIME_REVIEW',source_checkpoint_sha256=CPHASH,gate_sha256='8ba50ded9738abe069fac6ec213db31777d25eaefc7712d9fb57d2b7c3fa1d61',gate_path='orchestrator/pre_qa_29_reentry_diagnostic_ready.json',proposed_output='docs/qa/evidence/TASK-0032/qa_cycle_18_reentry_diagnostic_v2',approved_source_delta=DELTA,diagnostic_only=True)
for p,h in DELTA.items():recipe['static_pins'][p]=h
for p,h in {CP:CPHASH,APPROVAL:AHASH,recipe['gate_path']:recipe['gate_sha256']}.items():recipe['static_pins']['docs/qa/evidence/TASK-0032/'+p]=h
profile=read(OLD/'current_profile.json');profile['raw_sha256']='712ef701b5c64968c6a3f4dd400a5875b8ebc63b5a8eb9462702cde307583f77'
save(OUT/'current_profile.json',profile)
for key,value in list(recipe.items()):
 if isinstance(value,dict) and 'raw_sha256' in value:recipe[key]=profile
save(OUT/'recipe.json',recipe)
diff=[]
for p in OUT.iterdir():
 if (OLD/p.name).exists():diff.extend(difflib.unified_diff((OLD/p.name).read_text().splitlines(True),p.read_text().splitlines(True),fromfile='reentry_v1/'+p.name,tofile='reentry_diagnostic_v2/'+p.name))
(OUT/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
print(json.dumps({'out':str(OUT),'files':len(list(OUT.iterdir())),'source_utility_sha256':sha(OUT/'source_expectations_diag.py'),'collector_sha256':sha(OUT/'console_capture.mjs'),'recipe_sha256':sha(OUT/'recipe.json')}))
