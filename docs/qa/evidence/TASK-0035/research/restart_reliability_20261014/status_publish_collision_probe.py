"""Original bootstrap publisher against disposable research files, no native APIs."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
spec = importlib.util.spec_from_file_location('research_bootstrap_publish', ROOT / 'tools/xr_demo_kit_bootstrap.py')
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)
scratch = Path(__file__).parent / 'publish-collision-scratch'
scratch.mkdir(exist_ok=True)
for name in ('status.json', 'status.tmp', 'bootstrap-diagnostic.json'):
    assert not (scratch / name).exists(), 'Use a fresh research scratch directory'
run_id = 'c' * 32
facts = bootstrap.empty_facts(run_id)
bootstrap.publish(scratch, facts)
result = dict(no_native_or_production_actions=True, published_initial=True)
with (scratch / 'status.json').open('r', encoding='utf-8') as reader:
    reader.read()
    for action, function in (
        ('original_publish_with_reader_open', lambda: bootstrap.publish(scratch, facts)),
        ('original_failure_report_with_reader_open', lambda: bootstrap.report_failure(scratch, run_id, 'observations')),
    ):
        try:
            function()
            result[action] = dict(succeeded=True)
        except Exception as error:
            result[action] = dict(succeeded=False, exception_class=type(error).__name__,
                                  winerror=getattr(error, 'winerror', None))
bootstrap.publish(scratch, facts)
result['publish_succeeds_after_reader_closes'] = True
result['diagnostic_exists'] = (scratch / 'bootstrap-diagnostic.json').exists()
Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result))
