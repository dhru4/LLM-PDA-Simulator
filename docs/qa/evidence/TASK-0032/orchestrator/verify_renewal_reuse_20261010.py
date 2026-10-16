"""Read-only Root review; do not rerun the historical renewal wait."""
import hashlib,json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');BASE=ROOT/'docs/qa/evidence/TASK-0032'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
receipt=BASE/'qa_cycle_17/renewal_reuse_review_v2.json'
assert sha(receipt)=='3eec421361c27f9b5d311821537dd8c480d7488147d54ecc524dd83dd673f206'
old=BASE/'qa_cycle_14/phase_checkpoint_final.json'
assert sha(old)=='6cce2b5fb32eed3c1c2dedce7844b91523e18adf4480420765f83f149d31dec7'
data=read(receipt);row=next(r for r in read(old)['checks'] if r['check_id']=='T32-browser_prepare_ui')
assert row['valid'] and row['status']=='PASS_CURRENT'
for f in data['expected_fingerprint']['files']:
    assert f in row['fingerprint_facts']['files'] and sha(ROOT/f['path'])==f['sha256'],f['path']
for p,h in data['expected_fingerprint']['metadata']['runtime'].items():
    assert row['dependency_facts']['runtime_before']['files'][p]==h
    assert row['dependency_facts']['runtime_after']['files'][p]==h and sha(Path(p))==h,p
for p,h in data['evidence'].items():assert row['evidence'][p]==h and sha(BASE/'qa_cycle_14'/p)==h,p
surface=data['study_service_narrow_surface'];raw=(ROOT/surface['path']).read_bytes()
start=raw.index(b'    def visual_presentation(');end=raw.index(b'    @property',start)
assert raw[start:end].decode()==surface['exact_added_method']
assert hashlib.sha256(raw[:start]+raw[end:]).hexdigest()=='6f9f6f290567947b76e85461bae119ce7df724087f2a2c533b04f79ee7d6ad45'
print(json.dumps({'verified':'ordinary renewal selected/stale projection and later PREPARE only','files':len(data['expected_fingerprint']['files']),'runtime_files':len(data['expected_fingerprint']['metadata']['runtime']),'historical_evidence':len(data['evidence']),'new_runtime':False,'other_reconnect_variants':'NOT_EXECUTED'}))
