"""Root authority for explicit connection-only scope and exact native rollback."""
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, sha256_json

EXTERNAL = Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce')
original = json.loads((EXTERNAL / 'task36-r1-anchor.json').read_text())
assert sha256_json(original) == '89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89'
prior = json.loads((EXTERNAL / 'task36-r2-anchor.json').read_text())
assert sha256_json(prior) == '1fa85e9190575dcc55f868490f8ee3e1694ac3082ed4c5bbca698660312d63fe'
manifest = ROOT / 'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'
raw = manifest.read_bytes()
with (HERE / 'manifest_before_connection_r3.md').open('xb') as file:
    file.write(raw)
record = parse_pre_qa_manifest(manifest)
assert record['obligations'] == prior['obligations']
anchor = dict(original, task_revision='TASK-0036-r3',
              researcher_approval_reference='researcher-connection-only-qa-20261015',
              supersedes_anchor_digest=sha256_json(prior),
              scope_decision='Researcher explicitly excludes Omniverse shutdown repair; restore all native production and added shutdown tests to preserved pre-repair4 bytes. Original 29 connection/presentation/preservation obligations retained. One additional connection-focused QA cycle authorized; prior FAIL evidence remains unchanged.')
authority = 'Orchestrator under researcher-connection-only-qa-20261015'
obligations = anchor['obligations']
obligation_digest = pre_qa_obligation_digest(dict(record, obligations=obligations, freeze_authority=authority))
canonical = sha256_json(anchor)
target = EXTERNAL / 'task36-r3-anchor.json'
with target.open('x', encoding='utf-8') as file:
    json.dump(anchor, file, indent=2)
target.chmod(stat.S_IREAD)
text = raw.decode('utf-8')
section = text.index('### Frozen Pre-QA obligations')
start = text.index('```json', section) + len('```json')
end = text.index('```', start)
text = text[:start] + '\n' + json.dumps({'schema':'llm_pda_pre_qa_v1', 'task_id':'TASK-0036', 'obligations':obligations}, indent=2) + '\n' + text[end:]
values = {'pre_qa_freeze_authority':authority, 'pre_qa_task_revision':'`TASK-0036-r3`',
          'pre_qa_researcher_approval_reference':'`researcher-connection-only-qa-20261015`',
          'pre_qa_obligation_digest':'`'+obligation_digest+'`'}
for key, value in values.items():
    text, count = re.subn(r'(\*\*'+key+r':\*\* )[^\r\n]+', lambda match:match[1]+value, text, count=1)
    assert count == 1
text = text.replace('task36-r2-anchor.json`. Expected canonical', 'task36-r3-anchor.json`. Expected canonical', 1)
manifest.write_text(text, encoding='utf-8', newline='')
assert parse_pre_qa_manifest(manifest)['obligations'] == obligations
runner = (HERE / 'run_pre_qa.py').read_text()
runner = runner.replace('task36-r1-anchor.json', 'task36-r3-anchor.json')
runner = runner.replace('89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89', canonical)
runner = runner.replace("'pre_qa_' + label", "'pre_qa_r3_' + label")
with (HERE / 'run_pre_qa_r3.py').open('x', encoding='utf-8', newline='') as file:
    file.write(runner)
receipt = {'anchor':str(target), 'canonical_sha256':canonical,
           'obligation_digest':obligation_digest, 'obligations':len(obligations),
           'revision':'TASK-0036-r3', 'prior_anchors_preserved':True,
           'scope_decision':anchor['scope_decision'],
           'runner_sha256':hashlib.sha256((HERE / 'run_pre_qa_r3.py').read_bytes()).hexdigest()}
with (HERE / 'connection-r3-freeze.json').open('x', encoding='utf-8') as file:
    json.dump(receipt, file, indent=2)
print(json.dumps(receipt))
