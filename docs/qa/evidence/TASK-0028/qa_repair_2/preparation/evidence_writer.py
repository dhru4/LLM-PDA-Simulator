"""Preparation-only bounded Windows evidence replacement, no native imports."""
import json
import time


def write_evidence(path, value, retry_records):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2), encoding='utf-8')
    started = time.monotonic()
    denied = []
    try:
        for attempt in range(20):
            try:
                temporary.replace(path)
                return
            except PermissionError as exc:
                # Windows reader sharing violation only. Other write failures
                # propagate and remain collection errors.
                if getattr(exc, 'winerror', None) != 5:
                    raise
                denied.append({'attempt': attempt + 1, 'winerror': exc.winerror,
                               'elapsed_seconds': time.monotonic() - started})
                if attempt == 19:
                    raise
                time.sleep(0.01)
    finally:
        retry_records.append({'path': str(path), 'attempts': len(denied) + (1 if len(denied) < 20 else 0),
                              'denied': denied, 'elapsed_seconds': time.monotonic() - started,
                              'temporary_remains': temporary.exists()})
