"""Preserve original Task9 scope plus the explicitly approved repair4 delta."""
import hashlib
import json
import sys
from verify_preservation import ALLOWED, OUT, ROOT

REPAIR4_ALLOWED = ALLOWED | {
    'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py',
    'tests/test_xr_warning_view.py',
}

if __name__ == '__main__':
    baseline = json.loads((OUT / 'initial_checkout.json').read_text(encoding='utf8'))
    protected = {p: h for p, h in baseline['tracked_sha256'].items()
                 if p not in REPAIR4_ALLOWED}
    changed = [p for p, h in protected.items() if not (ROOT / p).is_file()
               or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
    result = {'protected_count': len(protected), 'unexpected_changes': changed,
              'passed': not changed, 'baseline': baseline['head'],
              'additional_authorized_paths': sorted(REPAIR4_ALLOWED - ALLOWED)}
    label = sys.argv[1]
    assert label.replace('_', '').isalnum()
    with (OUT / ('preservation_repair4_' + label + '.json')).open('x', encoding='utf8') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    raise SystemExit(1 if changed else 0)
