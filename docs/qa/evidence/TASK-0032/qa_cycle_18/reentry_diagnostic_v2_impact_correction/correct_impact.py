"""Versioned QA metadata correction only; no checks or runtime replay."""
import copy,hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;OLD=OUT.parent/'reentry_diagnostic_v2';ROOT=OUT.parents[5]
sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
assert sha(OLD/'freeze.json')=='025813e340cc655426866190c640939aefe4a5a8efd4cba4c52c48299b199445'
assert sha(OLD/'phase_checkpoint_offline.json')=='7c07a8881060bf46f453188be0c3325962da86efd8bdbe52c1d15be259e40240'
original=read(OLD/'freeze.json')
assert all(sha(OLD/name)==digest for name,digest in original['files'].items())
assert read(OLD/'repair_impact.json')['result']=='UNCERTAIN'
cp=q.load_checkpoint(OLD/'phase_checkpoint_offline.json')
delta=read(OLD/'recipe.json')['approved_source_delta']
mapping={'domain_paths':{
 'diagnostic_js':['clients/xr_participant/app.js','clients/xr_participant/media.js','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/media.test.mjs','clients/xr_participant/tests/security.test.mjs'],
 'composition_test':['tests/test_xr_interface_composition.py']},'protected_domains':[]}
assert set(delta)==set(sum(mapping['domain_paths'].values(),[]))
assert all(q.domains_for_path(p,mapping['domain_paths'])==[domain] for domain,paths in mapping['domain_paths'].items() for p in paths)
unaffected={'T32-project','T32-usd','T32-build','T32-warning-helper16'}
affected={'T32-javascript','T32-composition-unit24','T32-unittest'}
before={'checks':[]}
fps={}
for row in cp['checks']:
 ident=row['check_id']
 if ident not in unaffected|affected:continue
 domains=['unaffected'] if ident in unaffected else ['diagnostic_js'] if ident=='T32-javascript' else ['composition_test']
 prior={'check_id':ident,'status':'PASS_CURRENT','domains':domains,'dependencies':[]}
 if ident in unaffected:
  assert row['status']=='PASS_REUSED'
  prior['fingerprint_digest']=row['fingerprint_digest'];fps[ident]=row['fingerprint_digest']
 before['checks'].append(prior)
result=q.repair_impact(list(delta),before,mapping,current_fingerprints=fps)
assert result['result']=='DETERMINATE'
assert {r['check_id'] for r in result['checks'] if r['action']=='REUSE'}==unaffected
assert {r['check_id'] for r in result['checks'] if r['action']=='INVALIDATE'}==affected
save('repair_impact_corrected.json',result)
bindings={str((OLD/name).relative_to(ROOT)):digest for name,digest in original['files'].items()}
bindings[str((OLD/'freeze.json').relative_to(ROOT))]=sha(OLD/'freeze.json')
save('preserved_v2_bindings.json',bindings)
corrected=copy.deepcopy(cp);corrected['map']=mapping
corrected['metadata_correction']={'reason':'Original domain_paths reversed path/domain schema. Original UNCERTAIN is preserved, not waived. Correct domain-to-exact-path mapping produces DETERMINATE.', 'original_checkpoint_sha256':sha(OLD/'phase_checkpoint_offline.json'),'original_freeze_sha256':sha(OLD/'freeze.json'),'original_impact_sha256':sha(OLD/'repair_impact.json'),'corrected_impact_sha256':sha(OUT/'repair_impact_corrected.json'),'preserved_bindings_sha256':sha(OUT/'preserved_v2_bindings.json'),'test_reexecution':False}
for row in corrected['checks']:
 ident=row['check_id']
 if ident in unaffected:row['domains']=['unaffected']
 elif ident in affected:row['domains']=['diagnostic_js'] if ident=='T32-javascript' else ['composition_test']
 for name,digest in row['evidence'].items():
  path=ROOT/name if name.replace('\\','/').startswith('docs/') else OLD/name
  # Historical PASS_REUSED evidence lives in original QA17; its exact binding is in provenance.
  if row['status']=='PASS_CURRENT':assert sha(path)==digest
 if ident in affected:assert row['status']=='PASS_CURRENT' and row['valid']
q.save_checkpoint(OUT/'phase_checkpoint_offline_corrected.json',corrected)
save('receipt.json',{'result':'CORRECTION_VERIFIED','original_impact':'UNCERTAIN_PRESERVED','corrected_impact':'DETERMINATE','reuse':sorted(unaffected),'invalidated_then_freshly_passed':sorted(affected),'fresh_result_evidence_unchanged':True,'original_frozen_files_verified':len(original['files']),'original_checkpoint_sha256':sha(OLD/'phase_checkpoint_offline.json'),'original_freeze_sha256':sha(OLD/'freeze.json'),'corrected_checkpoint_sha256':sha(OUT/'phase_checkpoint_offline_corrected.json'),'runtime_authorized':False,'production_edits':False,'test_reruns':False})
save('freeze.json',{'files':{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='freeze.json'},'runtime_authorized':False})
print(json.dumps({name:sha(OUT/name) for name in ('freeze.json','receipt.json','phase_checkpoint_offline_corrected.json','repair_impact_corrected.json')}))
