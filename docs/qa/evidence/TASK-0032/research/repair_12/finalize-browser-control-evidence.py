"""Research evidence receipt only; no imports/edits of production or execution."""
import hashlib, json
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = ROOT / 'docs/qa/evidence/TASK-0032/research/repair_12'
BASE = 'docs/qa/evidence/TASK-0032/'
def sha(data): return hashlib.sha256(data).hexdigest()
def file_sha(path): return sha((ROOT / path).read_bytes())
checkpoint_path = BASE + 'implementation/repair_12/production/checkpoint-after.json'
checkpoint = json.loads((ROOT / checkpoint_path).read_text(encoding='utf-8'))
differences = []
for path, expected in checkpoint['files'].items():
    if file_sha(path) != expected['sha256']:
        differences.append(path)
sources = [
    'clients/xr_gateway/wss_transport.js', 'clients/xr_gateway/protocol.js',
    'clients/xr_participant/client.js', 'clients/xr_participant/app.js',
    'clients/xr_participant/tests/app.test.mjs', 'clients/xr_participant/tests/security.test.mjs',
    BASE + 'qa_cycle_11/browser_run/native_observer.py',
    BASE + 'qa_cycle_11/browser_run/prepare.py',
    BASE + 'implementation/repair_12/control-recipe.json',
    BASE + 'implementation/repair_12/control_observation_01/client-result.json',
    BASE + 'implementation/repair_12/control_observation_01/native-result.json',
    BASE + 'implementation/repair_12/control_observation_01/acquisition-summary.json',
]
result = {
    'task': 'TASK-0032', 'cycle': 12, 'purpose': 'Research follow-up, no launch/production/test change',
    'checkpoint': {'path': checkpoint_path, 'sha256': file_sha(checkpoint_path),
                   'count': len(checkpoint['files']), 'differences': differences},
    'sources': {path: file_sha(path) for path in sources},
    'report': {'path': str((OUT / 'browser-control-observation-design.md').relative_to(ROOT)).replace('\\', '/'),
               'sha256': sha((OUT / 'browser-control-observation-design.md').read_bytes())},
    'official_sources': [
        'https://websockets.spec.whatwg.org/#dom-closeevent-code',
        'https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.kit.app/omni.kit.app.IApp.html',
        'https://docs.python.org/3.12/library/sys.html#sys.setprofile',
    ],
    'historical_control_cause': 'UNKNOWN', 'runtime_acceptance': False,
    'followup_execution': 'NOT_EXECUTED',
    'scope': ['clients/xr_gateway/wss_transport.js', 'clients/xr_participant/app.js',
              'clients/xr_participant/tests/app.test.mjs', 'clients/xr_participant/tests/security.test.mjs'],
}
observations_path = OUT / 'browser-control-observations.json'
observations_path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
manifest_path = ROOT / 'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before = manifest_path.read_bytes()
start = before.index(b'## 7. Research / Solution Design')
end = before.index(b'## 8. Orchestrator design decision', start)
addition = (
    '### Cycle12 successful control observation and browser evidence proposal\n\n'
    'Research read the one-shot production Node/native receipts: hello35/status102/catalog102ms, '
    'catalog1, coherent EMPTY/IDLE connected=true/ready=false/reason=invalid_state, clean owned shutdown; '
    'no browser/runtime acceptance or historical control cause established. Fresh ParticipantApp catalog '
    'refresh does not trigger renewal at sequence1. Browser bootstrap/IWER/full-permission/longer run and '
    'foreground/render/observer costs remain alternatives. Initial128 profiling rows do not cover later '
    'Connect; QA11 growing owner-thread JSON writes were not cost-measured.\n\n'
    'RECOMMEND_DESIGN_REVIEW: optional v4-only finite control callback on existing transport handlers, '
    'strict development_enabled===true through the existing serialized app sink. Four-file proposal: '
    'wss_transport.js, participant app.js, app.test.mjs, security.test.mjs; client.js forwards options '
    'already. Eleven exact primitive fields, connect-phase hello/status/catalog plus socket closure only, '
    '12 records/generation,24/client lifetime,512 bytes/record; no IDs/secrets/rawframes/messages/copy '
    'or behavior/deadline changes. Actual ParticipantApp->InterfaceClient->transport integration cases '
    'and silence/redaction/lifecycle budgets required. Separate bounded observer ring/worker flush and '
    'cadence window spanning manual Connect proposed for Root review, no launch.\n\n'
    'Evidence: research/repair_12/browser-control-observation-design.md SHA256' + result['report']['sha256'] +
    '; browser-control-observations.json SHA256' + sha(observations_path.read_bytes()) + '. '
    'Current corrected-shutdown source checkpoint SHA256' + result['checkpoint']['sha256'] +
    ', ' + str(result['checkpoint']['count']) + ' files checked, differences=' + str(differences) + '. '
    'Cumulative12 and frozen105/external authority unchanged; no automatic13. All IWER decoded stereo, '
    'separate installed Meta native, security and remaining QA still required.\n\n'
).encode('utf-8')
# Read current disk immediately before replacement; root may update other sections.
current = manifest_path.read_bytes()
if current != before:
    raise RuntimeError('manifest changed during receipt preparation; reread before append')
after = before[:end] + addition + before[end:]
manifest_path.write_bytes(after)
receipt = {'manifest_before': sha(before), 'manifest_after': sha(after),
           'prefix_before_section7_unchanged': after[:start] == before[:start],
           'sections8_onward_unchanged': after[after.index(b'## 8. Orchestrator design decision', start):] == before[end:],
           'report_sha256': result['report']['sha256'],
           'observations_sha256': sha(observations_path.read_bytes()),
           'source_checkpoint_sha256': result['checkpoint']['sha256'],
           'source_count': result['checkpoint']['count'], 'source_differences': differences}
(OUT / 'browser-control-section7-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps(receipt))
