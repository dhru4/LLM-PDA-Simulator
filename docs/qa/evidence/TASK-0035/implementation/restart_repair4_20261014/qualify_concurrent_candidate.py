"""Disposable original publisher/candidate reader qualification; no native app."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools import xr_demo_runtime as runtime
from tools import xr_demo_kit_bootstrap as bootstrap


def main():
    counts = dict(writes=0, reads=0, reacquired=0, max_attempts=0, max_acquisition_ms=0.)
    failures = []; stop = threading.Event()
    with tempfile.TemporaryDirectory() as directory:
        run = Path(directory)
        assert not run.resolve().is_relative_to(ROOT)
        bootstrap.publish(run, bootstrap.empty_facts('a' * 32))
        def writer():
            try:
                while not stop.is_set():
                    bootstrap.publish(run, bootstrap.empty_facts('a' * 32))
                    counts['writes'] += 1
            except Exception as error:
                failures.append(dict(stage='writer', exception=type(error).__name__))
        worker = threading.Thread(target=writer); worker.start()
        began = time.perf_counter()
        try:
            while time.perf_counter() - began < 3:
                trace = {}
                facts = runtime.read_status(run / 'status.json', 'a' * 32, runtime.os.getpid(), diagnostic=trace)
                if facts is None:
                    failures.append(runtime.finite_status_diagnostic(trace)); break
                counts['reads'] += 1
                counts['reacquired'] += int(trace['status_attempts'] > 1)
                counts['max_attempts'] = max(counts['max_attempts'], trace['status_attempts'])
                counts['max_acquisition_ms'] = max(counts['max_acquisition_ms'], trace['status_acquisition_ms'])
        finally:
            stop.set(); worker.join(timeout=3)
        assert not worker.is_alive()
        seconds = time.perf_counter() - began
    result = dict(repair_counter='4 (single additional authorized cycle)',
        original_functions_no_replacement=True, native_application_started=False,
        private_runtime_touched=False, disposable_external_temp=True,
        seconds=round(seconds, 6), counts=counts, failures=failures,
        perf_counter=time.get_clock_info('perf_counter').implementation,
        bootstrap_unchanged=hashlib.sha256((ROOT / 'tools/xr_demo_kit_bootstrap.py').read_bytes()).hexdigest() == 'f643863558af072e90fd011c18c3a7af3acfddd1b8f64f0c1b90c756d042a98a',
        sources={p:hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                 ('tools/xr_demo_runtime.py', 'tools/xr_demo_kit_bootstrap.py')})
    result['passed'] = not failures and result['bootstrap_unchanged'] and counts['reacquired'] > 0
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(result, sort_keys=True))
    return 0 if result['passed'] else 1


if __name__ == '__main__': raise SystemExit(main())
