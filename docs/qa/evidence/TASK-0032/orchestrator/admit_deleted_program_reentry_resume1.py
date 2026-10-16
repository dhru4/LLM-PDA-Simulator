"""Root exact combined runtime admission after independently reviewed repair and QA."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032';H=E/'qa_cycle_18/deleted_program_reentry_v1'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H))
from tools.qa import qa_harness as q
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pins={'freeze.json':'893fa7357d16dfe090bec185880bfa0a2a734f20972a339a74394e6f009b23e3','recipe.json':'1443e04649d331b8d03e71fb3864c2e83e9e63ca2a535ebf980e09274dede4ff','phase_checkpoint_offline.json':'7c9a4741bd5ef8547f132ce03f6b97025881cd22010594cea9ce427a7bf605ab','report.md':'bd0b700aa03e6270640791a65cba6b3682efd7d275495fe86e48cafbdce8be6d','repair_impact.json':'89b7b22f2a242822d325e6f3012f9aae93b014e2f5c7227e1adf423c8a9e458f','reuse_decision.json':'85bed872741dd021c02fa792b00c84c13dd67c8703a76e39bf7744f1a79ab823'}
for p,h in pins.items():assert sha(H/p)==h,p
frozen=read(H/'freeze.json')['files'];assert len(frozen)==42
for p,h in frozen.items():assert sha(H/p)==h,p
recipe=read(H/'recipe.json');assert len(recipe['static_pins'])==recipe['static_pin_count']==93
for p,h in recipe['static_pins'].items():assert sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h,p
package=read(H/'package_manifest.json');assert len(package['files'])==42
for p,h in package['files'].items():assert sha(Path(package['path'])/p)==h,p
o=load('root_restore_source',H/'source_expectations_restore.py');source=o.snapshot()
assert source['count']==54 and source['unchanged']==51 and not source['mismatches']
assert o.CHECKPOINT_SHA=='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
assert not o.preservation()['failures']
gate=E/'orchestrator/pre_qa_30_deleted_program_ready.json'
assert sha(gate)=='aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569' and read(gate)['result']=='PRE_QA_READY'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
expected='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a';warning_expected='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert q.sha256_json(read(anchor))==expected and q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json')))==warning_expected
old=H.with_name('combined_reentry_v3');diag=H.with_name('reentry_diagnostic_v2')
for name in ('bootstrap.py','preflight.py','package_manifest.json','observation.py','residual_observation.py','publication.py','native_observer.py','phase_guard.py','cleanup_steps.py','test_cleanup_steps.py','test_phase_guard.py'):assert sha(H/name)==sha(old/name),name
assert (H/'supervisor.py').read_text(encoding='utf-8-sig')==(old/'supervisor.py').read_text(encoding='utf-8-sig').replace('import source_expectations_v17 as o','import source_expectations_restore as o')
assert (H/'running_exit.mjs').read_text(encoding='utf-8-sig')==(old/'running_exit.mjs').read_text(encoding='utf-8-sig').replace('qa_cycle_18_combined_reentry_v3','qa_cycle_18_deleted_program_reentry_v1')
assert sha(H/'diagnostic_schema.mjs')==sha(diag/'diagnostic_schema.mjs')
assert (H/'console_capture.mjs').read_text(encoding='utf-8-sig')==(diag/'console_capture.mjs').read_text(encoding='utf-8-sig').replace('qa_cycle_18_reentry_diagnostic_v2','qa_cycle_18_deleted_program_reentry_v1')

R=H.with_name('deleted_program_reentry_resume1_v1')
resume_pins={'freeze.json':'dacc4fc2712d2cc89633c2147d1faced69407276eaa42df8e7eabf7fec6dc7c1','recipe.json':'7e09aaa1c45a8d76358ed9a697cf10ec09abb21a0738f85b0b43314c410fbfd4','phase_checkpoint_offline_resume.json':'9b767ffa1ef593a7a483e00cacfdc5d380a758d146ef10fdb4191ae0c7e1b1c8','verification.json':'9aac2991c32e026f385e78a806c2d69b73886bc521ac141b1aa10b9406011747','current_profile.json':'1f03974ffacfe6db62b823665abf339608556ee57954f8fc97a726bc0d632920'}
for name,digest in resume_pins.items():assert sha(R/name)==digest,name
resume_files=read(R/'freeze.json')['files'];assert len(resume_files)==25
for name,digest in resume_files.items():assert sha(R/name)==digest,name
namespace_files={'console_capture.mjs','running_exit.mjs','test_console_capture.mjs','test_running_exit.mjs','browser_steps.md'}
metadata_files={'recipe.json','current_profile.json','phase_checkpoint_offline_resume.json','verification.json','report.md','scoped.diff'}
for name in resume_files:
    if name in metadata_files:continue
    if name in namespace_files:
        assert (R/name).read_bytes()==(H/name).read_bytes().replace(b'qa_cycle_18_deleted_program_reentry_v1',b'qa_cycle_18_deleted_program_reentry_v1_resume1'),name
    else:assert sha(R/name)==sha(H/name),name
assert namespace_files<=set(resume_files)
resume_recipe=read(R/'recipe.json')
assert set(resume_recipe)==set(recipe)|{'resume'}
assert recipe['schema']=='task32_deleted_program_reentry_v1' and resume_recipe['schema']=='task32_deleted_program_reentry_resume1_v1'
for key in recipe:
    if key not in {'schema','profile_facts','proposed_output'}:assert resume_recipe[key]==recipe[key],key
original_checks=read(H/'phase_checkpoint_offline.json')
resume_checks=read(R/'phase_checkpoint_offline_resume.json')
assert resume_checks['checks']==original_checks['checks'] and len(resume_checks['checks'])==9
assert resume_checks['map']==original_checks['map'] and resume_checks['runtime']==original_checks['runtime']
assert sha(E/'qa_cycle_18_deleted_program_reentry_v1/sealed_hashes.json')=='c7a8835c123ed8d58fc85cf10daa738e2178af63762c0cf167a8124e70fb850c'
assert sha(E/'orchestrator/qa18_deleted_program_operator_wait_final_checkpoint.json')=='75b74429fa9c759fdae951aca8ddb5c971f78abde6abd992f2281eeb169978b8'

profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='8d342ff45abd28e418315706a67978abcfadd8689707a21255560f74955aa5f9'
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
pf=load('root_restore_preflight',H/'preflight.py').profile_snapshot(profile);assert pf==resume_recipe['profile_facts']
reuse=read(H/'reuse_decision.json')['comparisons'];assert len(reuse)==4
for row in reuse:
    assert set(row['projection_excludes'])<=set(o.DELTA)|set(o.prior.DELTA)
    if row['check_id']=='T32-warning-helper16':assert not row['projection_excludes']
    original=row['original_fingerprint'];ref=row['reference']
    assert ref['files']==[f for f in original['files'] if f['path'] not in row['projection_excludes']]
    now=q.fingerprint(ROOT,[f['path'] for f in ref['files']],ref['metadata'])
    assert now==row['current'] and q.compare_fingerprints(ref,now)['result']=='REUSE'
    for p,h in row['evidence_verified'].items():assert sha(ROOT/p)==h,p
cp=read(H/'phase_checkpoint_offline.json');mapping=cp['map'];assert set(sum(mapping['domain_paths'].values(),[]))==set(o.DELTA)
unaffected={'T32-project','T32-usd','T32-build','T32-warning-helper16'};affected={'T32-javascript','T32-composition-unit24','T32-unittest'}
before={'checks':[]};fps={}
for row in cp['checks']:
    assert row['valid']
    if row['status']=='PASS_CURRENT':
        for p,h in row['evidence'].items():assert sha(ROOT/p)==h,p
    ident=row['check_id']
    if ident in unaffected|affected:
        before['checks'].append({'check_id':ident,'status':'PASS_CURRENT','domains':['unaffected'] if ident in unaffected else ['panel_gl','composition_test'],'dependencies':[],**({'fingerprint_digest':row['fingerprint_digest']} if ident in unaffected else {})})
        if ident in unaffected:fps[ident]=row['fingerprint_digest']
impact=q.repair_impact(list(o.DELTA),before,mapping,current_fingerprints=fps)
assert impact==read(H/'repair_impact.json') and impact['result']=='DETERMINATE'
assert {r['check_id'] for r in impact['checks'] if r['action']=='REUSE'}==unaffected
assert {r['check_id'] for r in impact['checks'] if r['action']=='INVALIDATE'}==affected
for phase,n in (('javascript',63),('composition',24),('unittest',517),('helper_console',9),('helper_running_exit',4)):
    facts=read(H/(phase+'.json'));assert facts['exit']==0 and facts['runtime_before']==facts['runtime_after']==o.facts()
    log=(H/(phase+'.log')).read_text(encoding='utf-8-sig')
    assert (re.search(r'^(?:#|ℹ) tests '+str(n)+r'$',log,re.M) and re.search(r'^(?:#|ℹ) skipped 0$',log,re.M)) if phase in {'javascript','helper_console','helper_running_exit'} else re.search(r'Ran '+str(n)+r' tests',log)
hr=read(H/'helper_reuse.json');assert hr['status']=='PASS_REUSED' and hr['no_reexecution'] and hr['runtime']==o.facts()
assert sha(old/'tests.json')==hr['phase_guard']['tests_sha256'] and sha(old/'affected_test_0.log')==hr['phase_guard']['log_sha256']
assert sha(diag/'helper_cleanup.json')==hr['cleanup3']['result_sha256'] and sha(diag/'helper_cleanup.log')==hr['cleanup3']['log_sha256']
sealed_count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
    entries=read(seal)
    for p,h in entries.items():
        path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
        assert sha(path)==h,str(path)
    sealed_count+=len(entries)
assert sealed_count==4139
assert recipe['bounds']==read(old/'recipe.json')['bounds'] and recipe['bounds']['max_trials']==2
assert recipe['diagnostic_bounds']==read(old/'recipe.json')['diagnostic_bounds']
assert resume_recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_deleted_program_reentry_v1_resume1' and not (ROOT/resume_recipe['proposed_output']).exists()
receipt={'schema':'task32_root_deleted_program_reentry_v1_admission','runtime_authorized':True,'date':'2026-10-11','helper_freeze_sha256':pins['freeze.json'],'recipe_sha256':pins['recipe.json'],'profile_facts':pf,'source_checkpoint_sha256':o.CHECKPOINT_SHA,'pre_qa_ready_sha256':sha(gate),'original_anchor_canonical_sha256':expected,'warning_anchor_canonical_sha256':warning_expected,'bounds':recipe['bounds'],'diagnostic_bounds':recipe['diagnostic_bounds'],'pins':pins,'output':recipe['proposed_output'],'verified':{'helpers':42,'source':54,'unchanged':51,'static':93,'package':42,'historical_sealed_entries':sealed_count,'impact':'DETERMINATE','offline_fresh':'63JS/24composition/517Python/console9/runningExit4','unaffected_scoped_reuse':4},'rules':'ONE shared session, existing exact combinedv3 owner order: gen1 BOTH decoded, approvedselect/PREPARE, first unchangedno_warning trial runningEXIT/Confirm with exactlyone durable ABORT and freshnonrunning beforedisposal; gen2 explicitABORTED reconnect/noautoSTART and actualgeneration-specificConnected/stream_started/BOTHdecoded. Only ifrestored unlock second unchangedno_warning trial to naturalCOMPLETE, completedlocalEXIT, gen3 exactCOMPLETE reconnect/BOTHdecoded. Then invariant comparison and finalfrozenstoppedpublicprofileloss. Max2trials/3Connect/3Enter/2EXIT, no automaticretry. Freshmanualenrollment afteractualnative79/service17/package/TLS readiness and acceptedinstalledinventory beforefinitecredentials. Only fixedfiniteconsole5fieldlegacy plus separatefactoryenum, qualifybeforeConnect. No screenshotcomparison, passedMeta/warning/audio/quality/desktop/securitytrial replay, hiddenJS/private/vendorpatch/errorclearing/canvasreset orproductionchanges. Persistentknownfailure ornewindependenterror/crash stops/seals/proposedplan; nocrashinvestigation. Strictownedcleanup/identityguards unchanged. No extra lease/launch. FinalTask7PASS requires actualremainingfacts and independently reconciledfrozensecurity/confidence union, notfirstgenerationorunitresults. No Git fromthisadmission.','counter':{'regular_production_repairs':17,'increment':0},'full_task_pass':False,'git_actions_authorized':False}

receipt.update({'schema':'task32_root_deleted_program_reentry_resume1_admission','helper_freeze_sha256':resume_pins['freeze.json'],'recipe_sha256':resume_pins['recipe.json'],'output':resume_recipe['proposed_output'],'resume_pins':resume_pins,'prior_run_seal_sha256':'c7a8835c123ed8d58fc85cf10daa738e2178af63762c0cf167a8124e70fb850c','owner_authorization':'start the qa again. i am back. i can do the enrollment now','source_changed':False,'tests_replayed':False})
receipt['verified'].update({'original_helpers':42,'resume_helpers':25,'namespace_only_changes':sorted(namespace_files),'offline_rows_exact_reused':9})

dest=E/'orchestrator/qa18_deleted_program_reentry_resume1_admission.json';assert not dest.exists()
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'sealed_files_verified':sealed_count,'runtime_started':False}))
