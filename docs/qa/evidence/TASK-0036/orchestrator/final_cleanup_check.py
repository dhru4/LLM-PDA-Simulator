"""Read-only verification after researcher normally closed the final QA Kit."""
import hashlib
import json
import time
from pathlib import Path
import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
qa = HERE.parent / 'qa_cycle_4' / 'preflight'
supervisor = json.loads((qa / 'supervisor.json').read_text())
baseline = json.loads((HERE / 'initial_checkout.json').read_text())
scene = 'scenes/highway_v4_physics.usda'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
private = Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
record = {
    'at': time.time(), 'researcher_report': 'Closed the Omniverse window',
    'native_pid': supervisor['kit_pid'],
    'native_absent': not psutil.pid_exists(supervisor['kit_pid']),
    'reserved_listeners': [{'port': c.laddr.port, 'pid': c.pid}
        for c in psutil.net_connections('tcp')
        if c.status == 'LISTEN' and c.laddr.port in (19443, 19444, 49100)],
    'scene_sha256': sha(ROOT / scene),
    'scene_preserved': sha(ROOT / scene) == baseline['tracked_sha256'][scene],
    'retained_lease_exists': (private / 'runs' / 'launcher.lease.json').exists(),
    'retained_run_exists': (private / 'runs' / supervisor['run_id']).exists(),
    'forced_termination': False, 'private_run_deleted': False,
    'qa_verdict': 'FAIL', 'task_status': 'HUMAN_REVIEW_REQUIRED',
    'note': 'Human normal close is separate from failed automatic shutdown; quarantine retained.'
}
record['cleanup_observation_passed'] = record['native_absent'] and not record['reserved_listeners'] and record['scene_preserved']
with (HERE / 'final_human_close_20261015.json').open('x') as output:
    json.dump(record, output, indent=2)
print(json.dumps(record))
assert record['cleanup_observation_passed']
