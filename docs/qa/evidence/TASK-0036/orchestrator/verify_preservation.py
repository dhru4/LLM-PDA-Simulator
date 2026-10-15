"""Verify original tracked bytes outside the approved Task 9/acceptance scope."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
ALLOWED = {
    '.gitattributes',
    'clients/xr_participant/app.js', 'clients/xr_participant/media.js',
    'clients/xr_participant/panel.js', 'clients/xr_participant/copy.js',
    'clients/xr_participant/tests/app.test.mjs',
    'clients/xr_participant/tests/media.test.mjs',
    'clients/xr_participant/tests/input.test.mjs',
    'clients/xr_participant/tests/security.test.mjs',
    'clients/xr_participant/README.md', 'docs/XR_PARTICIPANT_INTERFACE.md',
    'docs/XR_DEMO_EXE.md',
    'tests/test_xr_interface_composition.py',
    'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md',
    'docs/tasks/active/TASK-0034-xr-task-08-dynamic-lan.md',
    'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md',
}

if __name__ == '__main__':
    baseline = json.loads((OUT / 'initial_checkout.json').read_text(encoding='utf8'))
    protected = {p: h for p, h in baseline['tracked_sha256'].items() if p not in ALLOWED}
    changed = [p for p, h in protected.items() if not (ROOT / p).is_file()
               or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
    result = {'protected_count': len(protected), 'unexpected_changes': changed,
              'passed': not changed, 'baseline': baseline['head']}
    label = sys.argv[1]
    assert label.replace('_', '').isalnum()
    with (OUT / ('preservation_' + label + '.json')).open('x', encoding='utf8') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    raise SystemExit(1 if changed else 0)
