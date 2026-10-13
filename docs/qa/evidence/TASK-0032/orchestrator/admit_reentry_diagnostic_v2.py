"""Root independent read-only admission; no test or runtime replay."""
import hashlib, importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
E = ROOT/'docs/qa/evidence/TASK-0032'
H = E/'qa_cycle_18/reentry_diagnostic_v2'
C = H.with_name('reentry_diagnostic_v2_impact_correction')
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(H))
from tools.qa import qa_harness as q
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
pins={H/'freeze.json':'025813e340cc655426866190c640939aefe4a5a8efd4cba4c52c48299b199445',H/'recipe.json':'e414751ce4b1eadd1a9cab91030aa6e03498186a234957a0d6239884f18a19ea',H/'phase_checkpoint_offline.json':'7c07a8881060bf46f453188be0c3325962da86efd8bdbe52c1d15be259e40240',C/'freeze.json':'02a1b8489bf65e672fac52691b7c4116309fb5ea2531fd40c4db070b77349d16',C/'receipt.json':'3649bd3e95fb6fafa54c184bf3dff0c075243794bac09159ce17f4ceda33490d',C/'phase_checkpoint_offline_corrected.json':'b7638efae904d142f15b2e58bba7e5474056730ef43299d9b4d91c70c2adea0d',C/'repair_impact_corrected.json':'48458e28342e5ad315629826d7ab6448cde6593107a4ccbfdec711a3db7ac97a'}
for p,h in pins.items(): assert sha(p)==h,str(p)
for folder,count in ((H,38),(C,5)):
    files=read(folder/'freeze.json')['files']; assert len(files)==count
    for p,h in files.items(): assert sha(folder/p)==h,p
for p,h in read(C/'preserved_v2_bindings.json').items(): assert sha(ROOT/p)==h,p
recipe=read(H/'recipe.json')
assert len(recipe['static_pins'])==89
for p,h in recipe['static_pins'].items(): assert sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h,p
package=read(H/'package_manifest.json'); assert len(package['files'])==42
for p,h in package['files'].items(): assert sha(Path(package['path'])/p)==h,p
o=load('root_diag_source',H/'source_expectations_diag.py')
source=o.snapshot(); assert not source['mismatches'] and source['count']==54 and source['unchanged']==48
assert not o.preservation()['failures']
gate=E/'orchestrator/pre_qa_29_reentry_diagnostic_ready.json'
assert sha(gate)=='8ba50ded9738abe069fac6ec213db31777d25eaefc7712d9fb57d2b7c3fa1d61' and read(gate)['result']=='PRE_QA_READY'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
expected='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
warning_expected='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert q.sha256_json(read(anchor))==expected
assert q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json')))==warning_expected
old=H.with_name('reentry_v1')
for name in ('bootstrap.py','native_observer.py','observation.py','residual_observation.py','preflight.py','publication.py','cleanup_steps.py'):
    assert sha(H/name)==sha(old/name),name
old_super=(old/'supervisor.py').read_text(encoding='utf-8-sig')
new_super=(H/'supervisor.py').read_text(encoding='utf-8-sig')
assert new_super==old_super.replace('import source_expectations_v17 as o','import source_expectations_diag as o')
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='712ef701b5c64968c6a3f4dd400a5875b8ebc63b5a8eb9462702cde307583f77'
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
pf=load('root_diag_preflight',H/'preflight.py').profile_snapshot(profile)
assert pf==recipe['profile_facts']
reuse=read(H/'reuse_decision.json')['comparisons']; assert len(reuse)==4
for row in reuse:
    assert set(row['projection_excludes'])<=set(o.DELTA)
    if row['check_id']=='T32-warning-helper16': assert not row['projection_excludes']
    original=row['original_fingerprint']; ref=row['reference']
    assert ref['files']==[f for f in original['files'] if f['path'] not in row['projection_excludes']]
    now=q.fingerprint(ROOT,[f['path'] for f in ref['files']],ref['metadata'])
    assert now==row['current'] and q.compare_fingerprints(ref,now)['result']=='REUSE'
    for p,h in row['evidence_verified'].items(): assert sha(ROOT/p)==h,p
cp=read(C/'phase_checkpoint_offline_corrected.json'); original_cp=read(H/'phase_checkpoint_offline.json')
mapping=cp['map']; assert set(sum(mapping['domain_paths'].values(),[]))==set(o.DELTA)
unaffected={'T32-project','T32-usd','T32-build','T32-warning-helper16'}
affected={'T32-javascript','T32-composition-unit24','T32-unittest'}
before={'checks':[]}; fps={}
for row,oldrow in zip(cp['checks'],original_cp['checks']):
    assert row['evidence']==oldrow['evidence'] and row['status']==oldrow['status'] and row['valid']
    ident=row['check_id']
    if row['status']=='PASS_CURRENT':
        for p,h in row['evidence'].items(): assert sha(ROOT/p)==h,p
    if ident in unaffected|affected:
        before['checks'].append({'check_id':ident,'status':'PASS_CURRENT','domains':row['domains'],'dependencies':[],**({'fingerprint_digest':row['fingerprint_digest']} if ident in unaffected else {})})
        if ident in unaffected: fps[ident]=row['fingerprint_digest']
impact=q.repair_impact(list(o.DELTA),before,mapping,current_fingerprints=fps)
assert impact==read(C/'repair_impact_corrected.json') and impact['result']=='DETERMINATE'
assert {r['check_id'] for r in impact['checks'] if r['action']=='REUSE'}==unaffected
assert {r['check_id'] for r in impact['checks'] if r['action']=='INVALIDATE'}==affected
for phase in ('javascript','composition','unittest','helper_console','helper_cleanup'):
    facts=read(H/(phase+'.json')); assert facts['exit']==0 and facts['runtime_before']==facts['runtime_after']==o.facts()
sealed_count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
    entries=read(seal)
    for p,h in entries.items():
        path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
        assert sha(path)==h,str(path)
    sealed_count+=len(entries)
assert sealed_count==3970
assert recipe['bounds']['max_trials']==0 and not (ROOT/recipe['proposed_output']).exists()
receipt={'schema':'task32_root_reentry_diagnostic_v2_admission','runtime_authorized':True,'date':'2026-10-11','pins':{str(p.relative_to(ROOT)):h for p,h in pins.items()},'source_checkpoint_sha256':o.CHECKPOINT_SHA,'pre_qa_ready_sha256':sha(gate),'original_anchor_canonical_sha256':expected,'warning_anchor_canonical_sha256':warning_expected,'profile_facts':pf,'bounds':recipe['bounds'],'output':recipe['proposed_output'],'verified':{'source':54,'unchanged':48,'static':89,'package':42,'historical_sealed_entries':sealed_count,'impact':'DETERMINATE','metadata_correction':'VERIFIED_WITHOUT_TEST_REPLAY'},'rules':'One focused EMPTY zero-trial session only: max2 Connect/max2 EnterXR/max1 stopped local EXIT/Confirm. No selection/PREPARE/START/RESET/ABORT/forced loss or Meta/warning/audio reruns. Fresh manual enrollment after actual native/package/TLS readiness. Qualify finite console before Connect; exact five-field legacy plus separate sdk_factory enum only. Stop/seal on new independent error or crash; do not investigate crash. Strict guarded cleanup, no identity bypass. No automatic remaining acceptance; EMPTY success is NOT_REPRODUCED_IN_EMPTY_PATH, not repaired ABORTED/COMPLETE recovery. No production changes or Git. Known factory result returns for Root same-cycle decision.','counter':{'regular_production_repairs':17,'increment':0},'full_task_pass':False,'git_actions_authorized':False}
dest=E/'orchestrator/qa18_reentry_diagnostic_v2_admission.json'; assert not dest.exists()
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'runtime_started':False,'sealed_files_verified':sealed_count}))
