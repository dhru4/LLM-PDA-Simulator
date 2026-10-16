"""Root design addendum before the additional Meta launcher edit."""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest,pre_qa_obligation_digest,validate_pre_qa_record
OUT=Path(__file__).resolve().parent
EXT=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
MANIFEST=ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
old=json.loads((EXT/'xr-task-03-kit1103-r2-preqa-anchor.json').read_text())
assert canonical(old)=='512c6d64392e9a4b16b5dc1d54ea2316d5b8bb2e704e5e286ce44cefd54dc1c3'
assert sha(ROOT/'tools/launch_meta_xr_simulator.py')=='54c798ee4ed262fdc729b6b71731308589d64047e93be1e6672be3d4ef734eda'
new=EXT/'xr-task-03-kit1103-r3-preqa-anchor.json';assert not new.exists()
authority={'schema':'task3_meta_profile_entry_authority_v1','task_id':'TASK-0028','repair_cycle':3,
 'approval_reference':'2026-10-03-researcher-approved-kit1103-runtime-migration',
 'parent_authority_sha256':'8f46e6a433aacae3cceef2adc234a0034a64356fd7bcc8a016953b8850ecd03c',
 'additional_file':'tools/launch_meta_xr_simulator.py',
 'additional_delta':'Actual migration launch only: invoke the new public migration prepare_profile helper after dry-run return and immediately before existing Popen; use pinned provenance. Legacy argv/environment/wait and original nine assertions unchanged.',
 'rationale':'Meta owns its own Popen path, so read-only build_command cannot provision the task-owned portable profile on first actual Meta launch.',
 'test_obligation':'Existing frozen test_portable_profile_identity_and_child_environment_isolation must also verify first actual Meta profile admission before Popen, dry-run zero mutation, and legacy path untouched.',
 'profile_policy':'Same absent-or-exclusive-task-owned root, reparse rejection and no old-profile changes; no new setting or runtime scope.'}
ap=OUT/'meta_profile_entry_authority.json';assert not ap.exists();ap.write_text(json.dumps(authority,indent=2)+'\n',encoding='utf-8')
obligations=list(old['obligations'])+[dict(requirement_id='XR3-R3-META-PROFILE-ENTRY',verification_type='value_equals',target=ap.relative_to(ROOT).as_posix(),expected=authority,required=True)]
anchor=dict(old,task_revision='xr-task-03-kit1103-r3',trust_design_revision='xr-task-03-kit1103-r3',obligations=obligations)
new.write_text(json.dumps(anchor,indent=2)+'\n',encoding='utf-8')
text=MANIFEST.read_text(encoding='utf-8');start=text.index('### Frozen Pre-QA obligations');end=text.index('\n## 7.',start)
section=text[start:end].replace('xr-task-03-kit1103-r2','xr-task-03-kit1103-r3')
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0028',obligations=obligations)
section=re.sub(r'```json\s*\{.*?\}\s*```',lambda _:'```json\n'+json.dumps(record,indent=2)+'\n```',section,count=1,flags=re.S)
MANIFEST.write_text(text[:start]+section+text[end:],encoding='utf-8')
digest=pre_qa_obligation_digest(parse_pre_qa_manifest(MANIFEST))
text=re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)',lambda m:m[1]+digest+m[2],MANIFEST.read_text(encoding='utf-8'),count=1)
MANIFEST.write_text(text,encoding='utf-8');assert validate_pre_qa_record(parse_pre_qa_manifest(MANIFEST))==[]
receipt={'anchor_path':str(new),'canonical_anchor_sha256':canonical(anchor),'obligations':len(obligations),'prior132_unchanged':anchor['obligations'][:132]==old['obligations'],'authority_raw_sha256':sha(ap),'obligation_digest':digest,'validation_errors':[]}
(OUT/'meta_entry_freeze_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt,indent=2))
