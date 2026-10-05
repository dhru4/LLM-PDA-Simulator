"""File-only wrapper successor; admits only fresh Root161 and affected-QA receipt."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import shutil

BASE=Path(__file__).resolve().parent
OLD=BASE/'moving_ego_acceptance_2'
NEW=BASE/'moving_ego_acceptance_3'
AUTHORITY=BASE.parent/'orchestrator/moving_anchor_authority.json'
AUTH_SHA='e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0'
assert hashlib.sha256(AUTHORITY.read_bytes()).hexdigest()==AUTH_SHA
authority=json.loads(AUTHORITY.read_text(encoding='utf-8'))
approved={
    'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py':'9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c',
    'tests/test_meta_xr_simulator.py':'42ffe414eb601f2f455271f5a5cc50af33482a37474e09207fc2178f50185316',
    'tests/test_kit1103_migration.py':'434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621',
    'docs/XR_META_SIMULATOR.md':'d9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c'}
assert authority['scope_approved_sha256']==approved
unchanged={
    'apps/kit1103/application_provenance.json':'2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151',
    'apps/kit1103/llmpda.sim.kit':'2e1542554eb135f57d1302fda026b66251efc9d9bcade43c4f9edb0954e0137d',
    'apps/kit1103/llmpda.xr.meta_simulator.kit':'55e8b93a223617bb5834f998c49ee8ebf403257763a3599ad5d188e19bf3fa55',
    'tools/launch_kit1103.py':'c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb',
    'tools/launch_meta_xr_simulator.py':'009f2634ddf4c3b2f0c6c0c4283dbf4bb7b4b96cc2b5da700f1c49bf679634ad'}
# Check pathname identity from preserved baseline without executing current candidate.
prior_rows=json.loads((BASE.parent/'source_before.json').read_text(encoding='utf-8-sig'))
prior_map={r['path']:r['sha256'] for r in prior_rows}
assert all(prior_map[k]==v for k,v in unchanged.items())
NEW.mkdir(exist_ok=False)
prior=json.loads((OLD/'preparation_checkpoint.json').read_text(encoding='utf-8'))
for row in prior['files']:
    source=Path(row['path']);assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256']
    shutil.copyfile(source,NEW/source.name)
shutil.copyfile(OLD/'reader_contract.md',NEW/'reader_contract.md')
helper_hashes={Path(row['path']).name:row['sha256'] for row in prior['files'] if Path(row['path']).name!='run_meta_visible.py'}
wrapper=NEW/'run_meta_visible.py'
text=wrapper.read_text(encoding='utf-8')
hold="    raise RuntimeError('PREPARATION_ONLY: await Root frozen successor gate, independently supplied trusted digest and exact source checkpoint; historical154 cannot admit changed candidate')"
assert text.count(hold)==1
admission='''    # Root independently supplied trusted literals; no candidate digest/default.
    expected_digest='b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8'
    tier1_path=HERE.parent/'tier1_moving_anchor_summary.json'
    tier1=json.loads(tier1_path.read_text(encoding='utf-8'))
    assert tier1['status']=='PASS' and tier1['gate_result']=='PRE_QA_READY'
    assert tier1['gate_required_count']==161 and tier1['expected_anchor_digest']==expected_digest
    assert tier1['source_checkpoint_matches'] is True
    if len(sys.argv)!=2:raise RuntimeError('Fresh Root161 readiness receipt required; no historical154 admission')
    root_gate_path=Path(sys.argv[1])
    root_gate=json.loads(root_gate_path.read_text(encoding='utf-8-sig'))
    assert root_gate['result']=='PRE_QA_READY' and len(root_gate['evidence'])==161 and not root_gate['failed_required_ids']
    assert root_gate['approved_anchor_digest']==expected_digest
    anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-moving-ego-anchor-override3-preqa-anchor.json')
    anchor_digest=hashlib.sha256(json.dumps(json.loads(anchor.read_text(encoding='utf-8-sig')),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest()
    assert anchor_digest==expected_digest
    authority_path=HERE.parent.parent/'orchestrator/moving_anchor_authority.json'
    assert hashlib.sha256(authority_path.read_bytes()).hexdigest()=='e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0'
    expected_sources=EXPECTED_SOURCES_LITERAL
    assert len(expected_sources)==9 and all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected for path,expected in expected_sources.items())
    expected_local=EXPECTED_LOCAL_LITERAL
    assert all((HERE/name).is_file() and hashlib.sha256((HERE/name).read_bytes()).hexdigest()==expected for name,expected in expected_local.items())
    root_gate_sha256=hashlib.sha256(root_gate_path.read_bytes()).hexdigest()
    assert tier1['root_gate_sha256']==root_gate_sha256
    tier1_sha256=hashlib.sha256(tier1_path.read_bytes()).hexdigest()
'''
admission=admission.replace('EXPECTED_SOURCES_LITERAL',repr({**approved,**unchanged})).replace('EXPECTED_LOCAL_LITERAL',repr(helper_hashes))
text=text.replace(hold,admission.rstrip())
wrapper.write_text(text,encoding='utf-8')
ast.parse(text)
for name in ('run_meta_visible.py','meta_visible_probe.py'):
    diff=''.join(difflib.unified_diff((OLD/name).read_text(encoding='utf-8').splitlines(True),(NEW/name).read_text(encoding='utf-8').splitlines(True),fromfile='moving_ego_acceptance_2/'+name,tofile='moving_ego_acceptance_3/'+name))
    (NEW/(name+'.diff')).write_text(diff,encoding='utf-8')
files=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(NEW.iterdir()) if p.suffix in ('.py','.json')]
cp={**prior,'files':files,'candidate_gate':'PENDING_ACTUAL_ROOT161_PRE_QA_READY_RECEIPT',
    'trusted_expected_digest':'b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8',
    'root_authority_sha256':AUTH_SHA,'expected_sources':{**approved,**unchanged},
    'candidate_checkpoint':'Root exact four-file proposal frozen; Implementation live handoff and fresh gate pending',
    'independent_affected_receipt':'PENDING QA after Root delegation; required tier1_moving_anchor_summary.json exact Root receipt SHA',
    'launch':'NOT_AUTHORIZED: no actual Root readiness/QA receipt yet; no tests/gate/native executed'}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(cp,indent=2),encoding='utf-8')
print(json.dumps({'status':'PREPARATION_ONLY','wrapper_sha256':hashlib.sha256(wrapper.read_bytes()).hexdigest(),
    'unchanged_probe_sha256':hashlib.sha256((NEW/'meta_visible_probe.py').read_bytes()).hexdigest(),
    'candidate_gate':cp['candidate_gate']}))
