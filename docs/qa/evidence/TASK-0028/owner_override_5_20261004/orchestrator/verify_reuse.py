"""Read-only readiness reuse checks; no tests or runtime actions."""
import hashlib
import importlib.util
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
CYCLE = OUT.parent
PREV = CYCLE.parent / 'owner_override_4_20261004'
ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-desktop-routing-override4-preqa-anchor.json')
EXPECTED_ANCHOR = 'b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533'
EXPECTED_OBLIGATIONS = 'd60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47'
EXPECTED_GATE = 'fe4e460869775e0734b70b7bbcb8eae9e3677adfacac0e7e79a4888cd0e133a9'

def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024), b''): h.update(block)
    return h.hexdigest()
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()

spec=importlib.util.spec_from_file_location('harness', ROOT/'tools/qa/qa_harness.py')
harness=importlib.util.module_from_spec(spec); spec.loader.exec_module(harness)
anchor=load(ANCHOR)
record=harness.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
gate_path=PREV/'orchestrator/pre_qa_desktop_routing_2.json'
gate=load(gate_path)
checks={
    'anchor_canonical_matches': harness.sha256_json(anchor)==EXPECTED_ANCHOR,
    'manifest_digest_matches': harness.pre_qa_obligation_digest(record)==EXPECTED_OBLIGATIONS,
    'manifest_obligations_match_anchor': record['obligations']==anchor['obligations'],
    'actual_prior_gate_bytes_match': sha(gate_path)==EXPECTED_GATE,
    'actual_prior_gate_pass': gate['result']=='PRE_QA_READY' and not gate['failed_required_ids'] and len(gate['evidence'])==168 and all(row['passed'] for row in gate['evidence']),
    'prior_gate_authority_matches': gate['approved_anchor_digest']==EXPECTED_ANCHOR and gate['candidate_obligation_digest']==EXPECTED_OBLIGATIONS,
    'prior_actual_execution': gate['execution']['actual_harness_execution'] is True,
    'approved_design': sha(CYCLE/'research/early-tor-native-hmi-design-r1.md')=='6d19e285434171144751fac155efde754834cc91313f75949de573f26c2324d6',
}
groups={}
def compare(name,rows):
    bad=[]
    for r in rows:
        p=Path(r['path']); p=p if p.is_absolute() else ROOT/p
        expected=r.get('sha256',r.get('expected'))
        actual=sha(p) if p.is_file() else None
        if actual != expected: bad.append(dict(path=str(p),expected=expected,actual=actual))
    groups[name]=dict(count=len(rows),mismatches=bad)
compare('prior_evidence',load(CYCLE/'prior_task3_snapshot.json')['files'])
compare('candidate',load(CYCLE/'source_before.json'))
protected=load(CYCLE.parent/'owner_override_1_20261003/qa/final_cycle_handoff/final_protected_source_scope.json')['rows']
compare('protected',[r for r in protected if r['group']=='protected'])
refs=dict(branch=git('branch','--show-current'),head=git('rev-parse','HEAD'),task2=git('rev-parse','xr/task-02-webxr-streaming'))
checks['git_refs']=refs==dict(branch='codex/xr-task-03-meta-xr-simulator',head='663bc46017d6ddff83acb283a8615e2e9c90b546',task2='663bc46017d6ddff83acb283a8615e2e9c90b546')
checks['all_fingerprints']=all(not g['mismatches'] for g in groups.values())
result=dict(utc=datetime.now(timezone.utc).isoformat(),checks=checks,groups=groups,refs=refs,
    prior_gate_path=str(gate_path),prior_gate_sha256=sha(gate_path),expected_anchor_digest=EXPECTED_ANCHOR,
    disposition='PASS_REUSED' if all(checks.values()) else 'INVALIDATED',
    limit='Read-only exact reuse admission; not new native TOR/HMI evidence and not a rerun of168 checks. Diagnostic fixture admission remains required before native dispatch.')
target=OUT/'readiness_reuse.json'
assert not target.exists()
target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
raise SystemExit(0 if all(checks.values()) else 1)
