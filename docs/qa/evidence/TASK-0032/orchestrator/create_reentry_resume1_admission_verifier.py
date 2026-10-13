"""Build the Root resume verifier from the previously reviewed full admission checks."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = (HERE / 'admit_deleted_program_reentry.py').read_text(encoding='utf-8')
replacements = {
    "assert sha(profile)=='98c96ab5da8223065282a40c209fec40568e2b4fd64735a3774c30c8d6cb46b2'": "assert sha(profile)=='8d342ff45abd28e418315706a67978abcfadd8689707a21255560f74955aa5f9'",
    "assert pf==recipe['profile_facts']": "assert pf==resume_recipe['profile_facts']",
    'assert sealed_count==4076': 'assert sealed_count==4139',
    "assert recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_deleted_program_reentry_v1' and not (ROOT/recipe['proposed_output']).exists()": "assert resume_recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_deleted_program_reentry_v1_resume1' and not (ROOT/resume_recipe['proposed_output']).exists()",
    "dest=E/'orchestrator/qa18_deleted_program_reentry_v1_admission.json';assert not dest.exists()": "dest=E/'orchestrator/qa18_deleted_program_reentry_resume1_admission.json';assert not dest.exists()",
}
for before, after in replacements.items():
    assert source.count(before) == 1, before
    source = source.replace(before, after)
insert = '''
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
for key in recipe:
    if key not in {'profile_facts','proposed_output'}:assert resume_recipe[key]==recipe[key],key
original_checks=read(H/'phase_checkpoint_offline.json')
resume_checks=read(R/'phase_checkpoint_offline_resume.json')
assert resume_checks['checks']==original_checks['checks'] and len(resume_checks['checks'])==9
assert resume_checks['map']==original_checks['map'] and resume_checks['runtime']==original_checks['runtime']
assert sha(E/'qa_cycle_18_deleted_program_reentry_v1/sealed_hashes.json')=='c7a8835c123ed8d58fc85cf10daa738e2178af63762c0cf167a8124e70fb850c'
assert sha(E/'orchestrator/qa18_deleted_program_operator_wait_final_checkpoint.json')=='75b74429fa9c759fdae951aca8ddb5c971f78abde6abd992f2281eeb169978b8'
'''
needle = "profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')"
assert source.count(needle) == 1
source = source.replace(needle, insert + '\n' + needle)
receipt_insert = '''
receipt.update({'schema':'task32_root_deleted_program_reentry_resume1_admission','helper_freeze_sha256':resume_pins['freeze.json'],'recipe_sha256':resume_pins['recipe.json'],'output':resume_recipe['proposed_output'],'resume_pins':resume_pins,'prior_run_seal_sha256':'c7a8835c123ed8d58fc85cf10daa738e2178af63762c0cf167a8124e70fb850c','owner_authorization':'start the qa again. i am back. i can do the enrollment now','source_changed':False,'tests_replayed':False})
receipt['verified'].update({'original_helpers':42,'resume_helpers':25,'namespace_only_changes':sorted(namespace_files),'offline_rows_exact_reused':9})
'''
needle = "dest=E/'orchestrator/qa18_deleted_program_reentry_resume1_admission.json';assert not dest.exists()"
assert source.count(needle) == 1
source = source.replace(needle, receipt_insert + '\n' + needle)
destination = HERE / 'admit_deleted_program_reentry_resume1.py'
assert not destination.exists()
destination.write_text(source, encoding='utf-8')
print(str(destination))
