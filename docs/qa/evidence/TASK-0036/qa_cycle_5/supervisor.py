"""QA5 native qualification via unchanged DemoController; one exclusive run."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FILES = ('native_probe.py', 'evidence_writer.py', 'observation.py', 'test_native_feature_contract.py', 'supervisor.py', 'plan.md')
EXPECTED_R1 = '1fa85e9190575dcc55f868490f8ee3e1694ac3082ed4c5bbca698660312d63fe'
PRIVATE = Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    if not path.exists():
        return []
    if path.stat().st_size > 1048576:
        raise ValueError('receipt_bound')
    lines = path.read_bytes().splitlines(keepends=True)
    return [json.loads(line) for line in lines if line.endswith(b'\n')]


def run(approved):
    admission = json.loads(approved.read_text())
    assert admission['approved'] is True and admission['kind'] == 'qa5_native_qualification'
    assert admission['expected_r2_digest'] == EXPECTED_R1
    expected = admission['files']
    assert set(expected) == set(FILES)
    assert all(digest(HERE / name) == expected[name] for name in FILES), 'reviewed_source_identity'
    gate = HERE/'pre-qa-independent.json'
    assert json.loads(gate.read_text())['result'] == 'PRE_QA_READY'
    assert all(r['exit_code']==0 for r in json.loads((HERE/'offline-results.json').read_text()))
    sys.path.insert(0, str(ROOT))
    from tools import xr_demo_runtime as runtime
    import psutil
    assert not [c for c in psutil.net_connections('tcp') if c.status == 'LISTEN' and c.laddr.port in (19443, 19444, 49100)], 'ports_free'
    # The original controller alone authenticates/archives an existing dead lease.
    out = HERE / 'native_qualification'
    out.mkdir(exist_ok=False)  # Reinvocation cannot silently launch another diagnostic.
    names = ('tools/xr_demo_runtime.py', 'tools/xr_demo_kit_bootstrap.py',
             'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py',
             'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py',
             'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py',
             'scenes/highway_v4_physics.usda', 'conditions/fixed_visual_audio.json')
    before = {name: digest(ROOT / name) for name in names}
    profile_before = (PRIVATE / 'launcher.profile.json').read_bytes()
    events = []
    lock = threading.Lock()
    record = {'kind': 'qa5_native_qualification', 'started_at': time.time(), 'events': events,
              'source_hashes': expected, 'protected_before': before}
    stop_sent = False

    def notify(state, facts):
        with lock:
            events.append({'state': state, 'at': time.time()})  # No arbitrary private facts.

    def popen(command, **kwargs):
        assert command[-2:] == ['--exec', str(ROOT / 'tools/xr_demo_kit_bootstrap.py')]
        command = list(command)
        command[-1] = str(HERE / 'native_probe.py')
        command += ['--/log/file=' + str(out / 'kit.log')]
        kwargs['env'] = dict(kwargs['env'], TASK36_QA_OUT=str(out))
        kwargs['stdout'] = console
        kwargs['stderr'] = subprocess.STDOUT
        child = subprocess.Popen(command, **kwargs)
        record['kit_pid'] = child.pid
        return child

    with (out / 'console.log').open('xb') as console:
        controller = runtime.DemoController(notify, popen=popen)
        worker = threading.Thread(target=controller.run_demo, args=(PRIVATE / 'launcher.profile.json',), daemon=True)
        worker.start()
        began = time.monotonic()
        try:
            while worker.is_alive() and time.monotonic() - began < 210:
                with lock:
                    ready = any(e['state'] == 'waiting' for e in events)
                    errored = any(e['state'] == 'error' for e in events)
                if ready:
                    (out / 'begin.json').write_text('{}')
                    break
                if errored:
                    raise RuntimeError('launcher_readiness_failed')
                time.sleep(.1)
            else:
                raise RuntimeError('readiness_timeout')
            while worker.is_alive() and time.monotonic() - began < 330:
                rows = read_rows(out / 'events.jsonl')
                if any(row.get('event') == 'ready_for_normal_stop' for row in rows):
                    record['normal_stop_at'] = time.time()
                    controller.stop('operator_stop')
                    stop_sent = True
                    break
                with lock:
                    if any(e['state'] == 'error' for e in events):
                        raise RuntimeError('launcher_error')
                time.sleep(.1)
            if not stop_sent:
                raise RuntimeError('probe_receipt_timeout')
        except BaseException as error:
            record['failure'] = type(error).__name__ + ':' + str(error)[:120]
        finally:
            if not stop_sent and not controller.cancel.is_set():
                controller.stop('operator_stop')
            worker.join(65)  # Observation only; unchanged production cleanup deadline.
            record.update(worker_stopped=not worker.is_alive(),
                          child_exit_code=controller.child.poll() if controller.child else None,
                          lease_absent=not (PRIVATE / 'runs/launcher.lease.json').exists(),
                          run_absent=controller.run is None or not controller.run.exists(),
                          protected_unchanged=all(digest(ROOT / name) == old for name, old in before.items()),
                          profile_unchanged=(PRIVATE / 'launcher.profile.json').read_bytes() == profile_before,
                          finished_at=time.time())
            record['listeners'] = [{'port': c.laddr.port, 'pid': c.pid} for c in psutil.net_connections('tcp')
                                   if c.status == 'LISTEN' and c.laddr.port in (19443, 19444, 49100)]
            record['native_events'] = read_rows(out / 'events.jsonl')
            native=record['native_events']
            record['outcome'] = 'PASS' if (not record.get('failure') and record['worker_stopped'] and record['child_exit_code']==0 and record['lease_absent'] and record['run_absent'] and record['protected_unchanged'] and record['profile_unchanged'] and not record['listeners'] and any(r.get('event')=='settled_complete' for r in native) and any(r.get('event')=='participant_retired' for r in native) and any(r.get('event')=='qualification_finished' and r['fixture_failed'] is False for r in native) and not any(r.get('event') in ('fixture_failure','diagnostic_observer_failure') for r in native)) else 'FAIL'
            archives=read_rows(out/'archives.jsonl')
            record['scientific_hashes_preserved']=len(archives)==2 and all(digest(Path(r['source']))==r['sha256'] and digest(out/r['copy'])==r['sha256'] for r in archives)
            if not record['scientific_hashes_preserved']:record['outcome']='FAIL'
            result_path=out/'writer-result.json'
            record['writer_result']=json.loads(result_path.read_text()) if result_path.exists() else None
            w=record['writer_result']
            if not w or w['error'] is not None or not w['closed'] or w['submitted']!=w['written']:record['outcome']='FAIL'
            (out / 'supervisor.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record.get(k) for k in ('outcome', 'child_exit_code', 'lease_absent', 'protected_unchanged', 'failure')}))
    return 0 if record['outcome']=='PASS' else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--approved-receipt', type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(run(args.approved_receipt))
