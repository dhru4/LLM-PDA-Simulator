"""Read-only closeout fingerprints for the one authorized additional cycle."""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
CYCLE = OUT.parent
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))

prior=load(CYCLE/'prior_task3_snapshot.json')
mismatches=[]
for row in prior['files']:
    path=Path(row['path'])
    expected=row.get('sha256',row.get('hash'))
    actual=sha(path) if path.is_file() else None
    if actual != expected.lower():mismatches.append(dict(path=str(path),expected=expected,actual=actual))
assert len(prior['files'])==2556
approved=load(OUT/'desktop_routing_authority.json')['scope_approved_sha256']
sources=[]
for row in load(CYCLE/'source_before.json'):
    expected=approved.get(row['path'],row['sha256'])
    actual=sha(ROOT/row['path'])
    sources.append(dict(path=row['path'],expected=expected,actual=actual,matches=actual==expected))
protected={
 'scenes/highway_v4_physics.usda':'22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266',
 'scenes/highway_v4_interface.json':'39a9d00380c5296da0d2c0de4f9d0ca35aa661890bb5d5289dcb9df8cff0c4d4',
 'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py':'421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d',
}
protected_rows=[dict(path=p,expected=h,actual=sha(ROOT/p),matches=sha(ROOT/p)==h) for p,h in protected.items()]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
git_state=dict(branch=git('branch','--show-current'),head=git('rev-parse','HEAD'),task2_ref=git('rev-parse','xr/task-02-webxr-streaming'))
result=dict(utc=datetime.now(timezone.utc).isoformat(),prior_evidence_count=2556,prior_evidence_mismatches=mismatches,candidate=sources,protected=protected_rows,git=git_state,
 expected_history='Original3/3 TRIPPED; additional1/2/3 FAIL preserved. Exactly additional4 authorized; no subsequent cycle.',
 check_scope='Read-only fingerprints/refs. Independent QA owns runtime/process/source-layer verdict; no runtime claim from file hashes.')
result['preserved']=not mismatches and all(v['matches'] for v in sources+protected_rows) and git_state==dict(branch='codex/xr-task-03-meta-xr-simulator',head='663bc46017d6ddff83acb283a8615e2e9c90b546',task2_ref='663bc46017d6ddff83acb283a8615e2e9c90b546')
target=OUT/'final_preservation.json'
assert not target.exists(),'Never overwrite closeout evidence'
target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(preserved=result['preserved'],prior_count=2556,mismatches=len(mismatches),git=git_state,receipt=str(target)),indent=2))
raise SystemExit(0 if result['preserved'] else 1)
