"""Detached evidence review only: no native imports, controls or source writes."""
import difflib
import hashlib
import json
import sys
from pathlib import Path

run = Path(sys.argv[1]).resolve()
out = run / (sys.argv[2] if len(sys.argv)>2 else 'independent_final_review')
out.mkdir(exist_ok=False)
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
state = read(run / 'native_evidence.json')
wrapper = read(run / 'wrapper.json')
summary = {'run': str(run), 'native_status': state['status'],
           'failed_checks': [row for row in state['checks'] if not row['passed']],
           'exceptions': state['exceptions'], 'cleanup': state.get('cleanup', []),
           'completed_cases': state.get('completed_cases', []),
           'boundary_checks': state.get('first_transition_iso', []),
           'source_review': [], 'session_review': [], 'log_hashes': [],
           'wrapper': {key: wrapper.get(key) for key in (
               'termination_kind', 'forced_termination', 'process_exit_code',
               'all_owned_absent_within_30s', 'remaining_owned',
               'owner_meta_preserved', 'shared_profile_rows_match')},
           'shutdown_samples': wrapper.get('owned_shutdown_samples', [])}
for index, case in enumerate(summary['completed_cases'], 1):
    prefix = case['case'].split('_',1)[0] + '_'  # Explicit resumed-case identity, not ordinal position.
    prepared_path = next(run.glob('raw_source_*_' + prefix + '*_prepared.json'))
    prepared = read(prepared_path)
    for label in ('finished_before_reset', 'after_reset'):
        path = next(run.glob('raw_source_*_' + prefix + '*_' + label + '.json'))
        current = read(path)
        diff = ''.join(''.join(difflib.unified_diff(
            prepared['texts'][key].splitlines(True), current['texts'][key].splitlines(True),
            fromfile='prepared:' + key, tofile=label + ':' + key))
            for key in prepared['texts'])
        target = out / (prefix + label + '_source.diff')
        target.write_text(diff, encoding='utf-8', newline='')
        summary['source_review'].append({'case': case['case'], 'phase': label,
            'before': str(prepared_path), 'after': str(path),
            'diff': str(target), 'sha256': sha(target),
            'changed_lines': [line for line in diff.splitlines()
                if line.startswith(('+', '-')) and not line.startswith(('+++', '---'))],
            'protected_iso': current['facts']['protected_iso'],
            'local_camera_exact': current['facts']['authored_transforms'][
                '/World/WizardVehicle1/Vehicle/DriverCamera'] == prepared['facts'][
                'authored_transforms']['/World/WizardVehicle1/Vehicle/DriverCamera'],
            'edit_target_exact': current['facts']['edit_target'] == prepared['facts']['edit_target']})
    for name, row in case['logs'].items():
        summary['log_hashes'].append({'case': case['case'], 'kind': name,
            'path': row['path'], 'expected': row['sha256'], 'actual': sha(row['path'])})
first = None
for record in state.get('layer_domain_records', []):
    path = run / record['artifact']
    current = read(path)
    assert sha(path) == record['sha256'], str(path)
    if first is None:
        first = current
    sid = current['exact_session_layer']
    assert sid == first['exact_session_layer']
    text = next(layer['text'] for layer in current['layers'] if layer['identifier'] == sid)
    original = next(layer['text'] for layer in first['layers'] if layer['identifier'] == sid)
    diff = ''.join(difflib.unified_diff(original.splitlines(True), text.splitlines(True),
        fromfile=first['label'], tofile=current['label']))
    target = out / (path.stem + '_session.diff')
    target.write_text(diff, encoding='utf-8', newline='')
    summary['session_review'].append({'artifact': str(path), 'label': current['label'],
        'session_identifier': sid, 'diff': str(target), 'sha256': sha(target),
        'other_anonymous_layers': [layer['identifier'] for layer in current['layers']
            if layer['anonymous'] and not layer['is_exact_session']],
        'renderer_values': current['renderer_values']})
log = (run / 'kit_run.log').read_text(encoding='utf-8', errors='replace')
summary['native_errors'] = [line for line in log.splitlines()
    if '[Error]' in line or '[Fatal]' in line or 'Traceback (most recent' in line]
summary['limitations'] = ['No numerical cross-version trajectory equivalence or heard-audio claim.',
    'Session changes require independent renderer-domain review; file presence is not PASS.']
(out / 'detached_review.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps({'cases': len(summary['completed_cases']),
    'failed_checks': summary['failed_checks'], 'exceptions': summary['exceptions'],
    'native_errors': summary['native_errors'], 'wrapper': summary['wrapper'],
    'source_changed_line_counts': [len(row['changed_lines']) for row in summary['source_review']],
    'cleanup': [{'name': row['name'], 'passed': row['passed']} for row in summary['cleanup']]}))
