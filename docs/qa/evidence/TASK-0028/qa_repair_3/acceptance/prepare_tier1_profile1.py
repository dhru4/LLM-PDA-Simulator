"""Create successor141 independent runner without altering prior evidence."""
from pathlib import Path
import ast
HERE=Path(__file__).resolve().parent
old=(HERE/'run_tier1.py').read_text()
new=old.replace('xr-task-03-kit1103-r3-preqa-anchor.json','xr-task-03-kit1103-profile1-preqa-anchor.json').replace('3d52110bd4b97a608bb302d00dba08a3906766e983806ad35658d90d4ac777a6','2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0').replace('d72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4','2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151').replace('phase_b3/source_checkpoint.json','profile_registry_correction/source_checkpoint.json')
new=new.replace("for row in checkpoint['source_files']:","for row in checkpoint['source_files'] + checkpoint['unchanged_other_candidate_files']:")
new=new.replace('==133 and','==141 and').replace('133/133','141/141').replace('Ran 376 tests','Ran 379 tests').replace("'original105_plus28':True","'original105_plus36':True,'gate_result':gate['result'],'gate_required_count':len(gate['evidence']),'expected_anchor_digest':EXPECTED,'source_checkpoint_matches':True")
new=new.replace('tier1_summary.json','tier1_profile1_summary.json').replace('independent_pre_qa.json','independent_pre_qa_profile1.json').replace('scope_before.json','scope_before_profile1.json').replace('scope_after_tier1.json','scope_after_tier1_profile1.json')
new=new.replace("(name+'.log')","('profile1_'+name+'.log')").replace("OUT/'unit_discovery.log'","OUT/'profile1_unit_discovery.log'")
new=new.replace("    for mode in ('desktop','xr'):","    checks.extend([('targeted_migration',['-m','unittest','discover','-s','tests','-p','test_kit1103_migration.py','-v']),('targeted_meta',['-m','unittest','discover','-s','tests','-p','test_meta_xr_simulator.py','-v'])])\n    for mode in ('desktop','xr'):")
ast.parse(new);(HERE/'run_tier1_profile1.py').write_text(new,encoding='utf-8')
