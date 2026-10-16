"""Root additive authority: researcher approved the prepared correction on 2026-10-03."""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest,pre_qa_obligation_digest,validate_pre_qa_record
OUT=Path(__file__).resolve().parent
EXT=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
MANIFEST=ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
QA=ROOT/'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
old=json.loads((EXT/'xr-task-03-kit1103-r3-preqa-anchor.json').read_text())
assert canonical(old)=='3d52110bd4b97a608bb302d00dba08a3906766e983806ad35658d90d4ac777a6'
assert sha(ROOT/'tests/test_kit1103_migration.py')=='257e33ec4d5ab0da5923de20ae739a661f331655a26640d4ccf916ee62e2701b'
assert sha(QA/'proposed_test_kit1103_migration.diff')=='4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a'
assert sha(QA/'proposed_test_kit1103_migration.py')=='45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111'
authority={
 'schema':'task3_qa_generated_metadata_authority_v1','task_id':'TASK-0028','repair_cycle':3,'additional_repair_cycles':0,
 'researcher_approval':'2026-10-03: yes apply the prepared QA correction and resume this cycle',
 'proposal_path':'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/metadata_assertion_proposal.md',
 'research_report_sha256':'35531620b13ccd7eb51825911ad9639ee914097212e0492af57d841734d980a4',
 'test_file':'tests/test_kit1103_migration.py',
 'before_test_sha256':'257e33ec4d5ab0da5923de20ae739a661f331655a26640d4ccf916ee62e2701b',
 'approved_test_sha256':'45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111',
 'approved_diff_sha256':'4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a',
 'logical':'C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml',
 'canonical':'C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2/config/extension.gen.toml',
 'baseline_raw_sha256':'1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618',
 'order_only_raw_sha256':'49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f',
 'scope':'Exact generated-cache file, logical alias, canonical junction endpoint, original expected digest, and only the two independently inspected byte variants. All23 existence checks and other22 raw checks remain strict.',
 'evidence_policy':'Preserve original raw mismatch, failed assertions, all snapshots and prior gates; no metadata restoration or automatic rebaseline. Prior full archive/license and junction birth/inode coverage stays NOT_CAPTURED.',
 'required_original_test':'test_meta_and_old_baseline_preservation',
 'additional_test':'test_shared_uiapp_generated_metadata_exact_variants_fail_closed',
 'production_changes':0,
}
ap=OUT/'qa_metadata_authority.json';new=EXT/'xr-task-03-kit1103-qa1-preqa-anchor.json'
assert not ap.exists() and not new.exists()
ap.write_text(json.dumps(authority,indent=2)+'\n',encoding='utf-8')
name=authority['additional_test']
obligations=list(old['obligations'])+[
 dict(requirement_id='XR3-QA-METADATA-AUTHORITY',verification_type='value_equals',target=ap.relative_to(ROOT).as_posix(),expected=authority,required=True),
 dict(requirement_id='XR3-QA-METADATA-TEST-EXISTS',verification_type='test_exists',target='tests/test_kit1103_migration.py#'+name,required=True),
 dict(requirement_id='XR3-QA-METADATA-TEST-PASS',verification_type='test_passes',target='tests.test_kit1103_migration.Kit1103MigrationTests.'+name,required=True),
]
anchor=dict(old,task_revision='xr-task-03-kit1103-qa1',trust_design_revision='xr-task-03-kit1103-qa1',obligations=obligations)
new.write_text(json.dumps(anchor,indent=2)+'\n',encoding='utf-8')
(OUT/'manifest_before_qa_metadata_correction.md').write_bytes(MANIFEST.read_bytes())
(OUT/'test_migration_before_qa_metadata_correction.py').write_bytes((ROOT/authority['test_file']).read_bytes())
text=MANIFEST.read_text(encoding='utf-8');start=text.index('### Frozen Pre-QA obligations');end=text.index('\n## 7.',start)
section=text[start:end].replace('xr-task-03-kit1103-r3','xr-task-03-kit1103-qa1')
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0028',obligations=obligations)
section=re.sub(r'```json\s*\{.*?\}\s*```',lambda _:'```json\n'+json.dumps(record,indent=2)+'\n```',section,count=1,flags=re.S)
MANIFEST.write_text(text[:start]+section+text[end:],encoding='utf-8')
digest=pre_qa_obligation_digest(parse_pre_qa_manifest(MANIFEST))
text=re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)',lambda m:m[1]+digest+m[2],MANIFEST.read_text(encoding='utf-8'),count=1)
MANIFEST.write_text(text,encoding='utf-8');assert validate_pre_qa_record(parse_pre_qa_manifest(MANIFEST))==[]
receipt=dict(anchor_path=str(new),canonical_anchor_sha256=canonical(anchor),obligations=len(obligations),prior133_unchanged=anchor['obligations'][:133]==old['obligations'],authority_raw_sha256=sha(ap),obligation_digest=digest,validation_errors=[],repair_cycle=3,additional_cycles=0)
(OUT/'qa_metadata_freeze_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2))
