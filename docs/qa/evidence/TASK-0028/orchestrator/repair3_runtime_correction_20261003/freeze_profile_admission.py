"""Root freezes the same-cycle Pre-QA repeat-launch correction before Implementation."""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest,pre_qa_obligation_digest,validate_pre_qa_record
OUT=Path(__file__).resolve().parent
EXT=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
MANIFEST=ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
old=json.loads((EXT/'xr-task-03-kit1103-qa1-preqa-anchor.json').read_text())
assert canonical(old)=='85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124'
design=ROOT/'docs/qa/evidence/TASK-0028/research/kit1103_migration/repair3-profile-registry-junction-design-r1.md'
assert sha(design)=='c0db2d0330e07d09eb7cf26f918a681be8b7221f1b090e3646f4b464e1cded8d'
source=ROOT/'apps/kit1103/application_provenance.json'
assert sha(source)=='d72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4'
assert sha(ROOT/'tests/test_kit1103_migration.py')=='45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111'
policy={
 'id':'omni.kit.uiapp-0.0.0+00c488ae',
 'allowed_relative_paths':['data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae','data/Kit/llmpda.sim.xr/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae'],
 'canonical_target':'C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2',
 'physical_ancestor_boundary':'C:/Users/Dhru/AppData/Local/ov/data/exts/v2',
 'required_reparse_tag':2684354563,
 'directories':['PACKAGE-LICENSES','config'],
 'files':[
  {'path':'config/extension.toml','bytes':396,'sha256':['e8444ee912e55db313e8cdfa80b541bc13cbf28c26ada6a72e095b1c212b4131']},
  {'path':'config/extension.gen.toml','bytes':378,'sha256':['1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618','49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f']},
  {'path':'PACKAGE-LICENSES/omni.kit.uiapp-LICENSE.md','bytes':418,'sha256':['413b0035da9b36b6a6bd28bd9c4e9c999a94b9dde31d149631ebd45f0c25513b']},
 ],
 'archive_url':'https://d4i3qtqj3r0z5.cloudfront.net/omni.kit.uiapp-9c47f1d908b37db2.zip',
 'registry_metadata_sha256':'176a34f49d475c6dcc01e0ce06dd5101199277d71c65593bd7f06b69d915ae33',
 'pin_scope':'Current installed supplemental dependency, not historical whole-archive proof; both links may be absent. Present entries must be exact Windows mount-point directory junctions; ordinary copies and all other reparse entries rejected.',
}
provenance=json.loads(source.read_text());assert 'profile_registry_packages' not in provenance
provenance['profile_registry_packages']=[policy]
proposal=OUT/'approved_profile_application_provenance.json';assert not proposal.exists()
proposal.write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
authority={
 'schema':'task3_profile_registry_admission_v1','task_id':'TASK-0028','repair_cycle':3,'additional_cycles':0,
 'approval_reference':'2026-10-03-researcher-approved-kit1103-runtime-migration',
 'routing':'PRE_QA_NOT_READY same-cycle ordinary project-owned repeat-launch correction under DEVELOPMENT_WORKFLOW4a; no new QA repair cycle.',
 'design_path':design.relative_to(ROOT).as_posix(),'design_sha256':sha(design),
 'scope':['tools/launch_kit1103.py','apps/kit1103/application_provenance.json','tests/test_kit1103_migration.py','docs/XR_META_SIMULATOR.md'],
 'approved_provenance_sha256':sha(proposal),'previous_provenance_sha256':sha(source),
 'supplemental_package_policy':policy,
 'narrowing':'Unlike the optional plain-copy path mentioned in the research proposal, Root authorizes only the documented observed directory-junction mechanism; copied directories at either special entry fail closed.',
 'invariants':'Pinned root/ancestors/marker and all unknown reparse entries remain strict. No-follow traversal, exact target and three-file inventory/hash/size checks, ancestor/nested reparse rejection, identity recheck; no new app lock/version, registry/profile/vendor/source/settings/scientific changes. Original214 graph and4959 kernel members unchanged. Owner-approved metadata QA predicate retained exactly.',
 'test_names':['test_profile_accepts_only_pinned_uiapp_registry_junctions','test_profile_registry_junction_tampering_fails_closed'],
}
ap=OUT/'profile_admission_authority.json';new=EXT/'xr-task-03-kit1103-profile1-preqa-anchor.json'
assert not ap.exists() and not new.exists()
ap.write_text(json.dumps(authority,indent=2)+'\n',encoding='utf-8')
obligations=list(old['obligations'])+[dict(requirement_id='XR3-PROFILE-ADMISSION-AUTHORITY',verification_type='value_equals',target=ap.relative_to(ROOT).as_posix(),expected=authority,required=True)]
for index,name in enumerate(authority['test_names'],1):
 obligations += [dict(requirement_id=f'XR3-PROFILE-TEST-EXISTS-{index}',verification_type='test_exists',target='tests/test_kit1103_migration.py#'+name,required=True),dict(requirement_id=f'XR3-PROFILE-TEST-PASS-{index}',verification_type='test_passes',target='tests.test_kit1103_migration.Kit1103MigrationTests.'+name,required=True)]
anchor=dict(old,task_revision='xr-task-03-kit1103-profile1',trust_design_revision='xr-task-03-kit1103-profile1',obligations=obligations)
new.write_text(json.dumps(anchor,indent=2)+'\n',encoding='utf-8')
(OUT/'manifest_before_profile_correction.md').write_bytes(MANIFEST.read_bytes())
for relative in authority['scope']:
 saved=OUT/'before_profile_correction'/relative;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes((ROOT/relative).read_bytes())
text=MANIFEST.read_text(encoding='utf-8');start=text.index('### Frozen Pre-QA obligations');end=text.index('\n## 7.',start)
section=text[start:end].replace('xr-task-03-kit1103-qa1','xr-task-03-kit1103-profile1')
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0028',obligations=obligations)
section=re.sub(r'```json\s*\{.*?\}\s*```',lambda _:'```json\n'+json.dumps(record,indent=2)+'\n```',section,count=1,flags=re.S)
MANIFEST.write_text(text[:start]+section+text[end:],encoding='utf-8')
digest=pre_qa_obligation_digest(parse_pre_qa_manifest(MANIFEST))
text=re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)',lambda m:m[1]+digest+m[2],MANIFEST.read_text(encoding='utf-8'),count=1)
MANIFEST.write_text(text,encoding='utf-8');assert validate_pre_qa_record(parse_pre_qa_manifest(MANIFEST))==[]
receipt=dict(anchor_path=str(new),canonical_anchor_sha256=canonical(anchor),obligations=len(obligations),prior136_unchanged=anchor['obligations'][:136]==old['obligations'],authority_raw_sha256=sha(ap),approved_provenance_sha256=sha(proposal),obligation_digest=digest,validation_errors=[],repair_cycle=3,additional_cycles=0)
(OUT/'profile_admission_freeze_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt,indent=2))
