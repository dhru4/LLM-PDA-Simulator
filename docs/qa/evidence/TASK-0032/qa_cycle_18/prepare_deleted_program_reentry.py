"""Materialize the exact reviewed combined recipe with new source expectations only."""
from pathlib import Path
import json,hashlib,shutil,difflib
R=Path(__file__).resolve().parents[5];E=R/'docs/qa/evidence/TASK-0032';N=E/'qa_cycle_18/deleted_program_reentry_v1';B=N.parent/'combined_reentry_v3';D=N.parent/'reentry_diagnostic_v2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not N.exists();N.mkdir()
names=['bootstrap.py','browser_steps.md','cleanup_steps.py','native_observer.py','observation.py','package_manifest.json','phase_guard.py','preflight.py','publication.py','residual_observation.py','running_exit.mjs','supervisor.py','test_cleanup_steps.py','test_phase_guard.py','test_running_exit.mjs']
for n in names:shutil.copyfile(B/n,N/n)
for n in ['diagnostic_schema.mjs','console_capture.mjs','test_console_capture.mjs']:shutil.copyfile(D/n,N/n)
for name in ['running_exit.mjs','test_running_exit.mjs','browser_steps.md']:
 p=N/name;s=p.read_text(encoding='utf-8').replace('qa_cycle_18_combined_reentry_v3','qa_cycle_18_deleted_program_reentry_v1')
 if name=='browser_steps.md':s=s.replace('Gate28','Gate30').replace('static86','static92')+'\nCurrent candidate is the exact three-path deleted-program restore correction. Historical first-generation/running-EXIT success remains preserved; the first no_warning trial here is solely necessary to create real ABORTED input to the repaired re-entry boundary. Require generation-specific Connected and stream_started plus actual BOTH decoded views for generations2 and3; a console record alone is insufficient. Existing sdk_factory enum and separate legacy schema stay bounded. No EMPTY-only diagnostic session or inferred historical live GL cause.\n'
 p.write_text(s,encoding='utf-8')
for name in ['console_capture.mjs','test_console_capture.mjs']:
 p=N/name;p.write_text(p.read_text(encoding='utf-8').replace('/qa_cycle_18_reentry_diagnostic_v2','/qa_cycle_18_deleted_program_reentry_v1'),encoding='utf-8')
p=N/'supervisor.py';p.write_text(p.read_text(encoding='utf-8').replace('import source_expectations_v17 as o','import source_expectations_restore as o'),encoding='utf-8')
utility='''"""Exact Root-supplied three-path restore delta on preserved diagnostic54."""
import importlib.util
from pathlib import Path
E=Path(__file__).resolve().parents[2];ROOT=E.parents[3]
spec=importlib.util.spec_from_file_location('_diagnostic_expectations',E/'qa_cycle_18/reentry_diagnostic_v2/source_expectations_diag.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
sha=prior.sha;read=prior.read;facts=prior.facts;preservation=prior.preservation
WS=prior.WS;PYTHON=prior.PYTHON;NODE=prior.NODE;ANCHOR=prior.ANCHOR;EXPECTED=prior.EXPECTED;WARNING_ANCHOR=prior.WARNING_ANCHOR;WARNING_EXPECTED=prior.WARNING_EXPECTED
CHECKPOINT=E/'implementation/repair_17/deleted_program_restore/checkpoint-after.json'
CHECKPOINT_SHA='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
APPROVAL=E/'orchestrator/deleted_program_hash_expectation_approval_20261011.json'
APPROVAL_SHA='b8797a5907b254dce9c2d83ca5b50ec0f676eb7ee26f1716164ad627bc243f76'
DELTA={'clients/xr_participant/panel.js':'e13a176fe6c13ad1e117aa28a8847301f0ee1a9f7e1cb900db023a6eb1bb01df','clients/xr_participant/tests/media.test.mjs':'0872b956a42378a8e1cf535aac608b47cccafe457f41b79f51d7b972ebbe7c5c','tests/test_xr_interface_composition.py':'022111d10e978af0ffb79030e17b333095004dfa9e36dd9f5557b5e12bb5b768'}
def snapshot():
 assert sha(prior.CHECKPOINT)==prior.CHECKPOINT_SHA and sha(CHECKPOINT)==CHECKPOINT_SHA and sha(APPROVAL)==APPROVAL_SHA
 assert sha(prior.base.CHECKPOINT)==prior.base.CHECKPOINT_SHA and sha(E/prior.APPROVAL)==prior.AHASH
 historic=read(prior.base.CHECKPOINT)['files'];old=read(prior.CHECKPOINT)['files'];new=read(CHECKPOINT)['files']
 assert len(new)==54 and set(new)==set(old)==set(historic)
 assert {p:old[p]['sha256'] for p in old if historic[p]['sha256']!=old[p]['sha256']}==prior.DELTA
 assert {p:new[p]['sha256'] for p in new if old[p]['sha256']!=new[p]['sha256']}==DELTA
 assert read(APPROVAL)['literal_override_changes']=={p:h for p,h in DELTA.items() if p.startswith('clients/')}
 current={p:sha(ROOT/p) for p in new}
 return {'count':54,'sha256':current,'mismatches':[p for p in new if current[p]!=new[p]['sha256']],'approved_delta':DELTA,'unchanged':51,'checkpoint_sha256':CHECKPOINT_SHA}
'''
(N/'source_expectations_restore.py').write_text(utility,encoding='utf-8')
delta={'clients/xr_participant/panel.js':'e13a176fe6c13ad1e117aa28a8847301f0ee1a9f7e1cb900db023a6eb1bb01df','clients/xr_participant/tests/media.test.mjs':'0872b956a42378a8e1cf535aac608b47cccafe457f41b79f51d7b972ebbe7c5c','tests/test_xr_interface_composition.py':'022111d10e978af0ffb79030e17b333095004dfa9e36dd9f5557b5e12bb5b768'}
recipe=read(B/'recipe.json');recipe.update(schema='task32_deleted_program_reentry_v1',status='DRAFT_TIER1_PENDING_ROOT_REVIEW',source_checkpoint_sha256='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e',gate_sha256='aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569',gate_path='orchestrator/pre_qa_30_deleted_program_ready.json',proposed_output='docs/qa/evidence/TASK-0032/qa_cycle_18_deleted_program_reentry_v1',approved_source_delta=delta)
recipe['static_pins']=read(D/'recipe.json')['static_pins'];recipe['static_pins'].update(delta)
for name,h in {'implementation/repair_17/deleted_program_restore/checkpoint-after.json':recipe['source_checkpoint_sha256'],recipe['gate_path']:recipe['gate_sha256'],'orchestrator/deleted_program_hash_expectation_approval_20261011.json':'b8797a5907b254dce9c2d83ca5b50ec0f676eb7ee26f1716164ad627bc243f76','qa_cycle_18/reentry_diagnostic_v2/source_expectations_diag.py':sha(D/'source_expectations_diag.py')}.items():recipe['static_pins']['docs/qa/evidence/TASK-0032/'+name]=h
profile=read(D/'current_profile.json');profile['raw_sha256']='98c96ab5da8223065282a40c209fec40568e2b4fd64735a3774c30c8d6cb46b2';recipe['profile_facts']=profile
recipe['reused']=['Prior warning/Meta/audio/desktop/protocol/audit/eventisolation proofs: exact claim/dependency review, no replay','Original runningEXIT PASS preserved; fresh first trial is necessary ABORTED reentry prerequisite only']
save(N/'current_profile.json',profile);save(N/'recipe.json',recipe)
runner=(D/'verify_tier1.py').read_text(encoding='utf-8').replace('import source_expectations_diag as o','import source_expectations_restore as o').replace('pre_qa_29_reentry_diagnostic_ready.json','pre_qa_30_deleted_program_ready.json').replace('8ba50ded9738abe069fac6ec213db31777d25eaefc7712d9fb57d2b7c3fa1d61','aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569')
runner=runner.replace(" run('helper_cleanup',[str(o.PYTHON),'-m','unittest','discover','-s',str(HERE),'-p','test_cleanup_steps.py','-v'],30)"," run('helper_running_exit',[str(o.NODE),'--test',str(HERE/'test_running_exit.mjs')],30)")
(N/'verify_tier1.py').write_text(runner,encoding='utf-8')
diff=[]
for p in N.iterdir():
 old=B/p.name if (B/p.name).exists() else D/p.name
 if old.exists():diff.extend(difflib.unified_diff(old.read_text(encoding='utf-8-sig').splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile=str(old.relative_to(E)),tofile=str(p.relative_to(E))))
(N/'scoped.diff').write_text(''.join(diff),encoding='utf-8')
print(json.dumps({'helper':str(N),'files':len(list(N.iterdir())),'runtime':'HELD','static_pins':len(recipe['static_pins'])}))
