"""Scalar observations only; preserve original native logs without copying payloads."""
import hashlib
import json
from pathlib import Path
import re

BASE = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/logs/Kit/llmpda.sim.xr/0.1')
names = ['183700', '184512', '185037', '190021']
patterns = {
    'participant_disable': "Processing ext disable request: 'llmpda.xr.participant-0.1.0'",
    'native_shutdown_start': '[XR] Shutdown start',
    'native_shutdown_end': '[XR] Shutdown end',
    'native_service_started': 'CloudXR service started successfully',
    'native_display_enabled': 'Send XRDisplayEnableEvent',
    'native_initial_render_failed': 'Render thread failed to render frame',
    'shutdown_cancellation': 'Shutdown cancellation was requested',
}
rows = []
for suffix in names:
    path = BASE / f'kit_20261014_{suffix}.log'
    raw = path.read_bytes()
    observations = []
    for number, line in enumerate(raw.decode('utf-8', errors='replace').splitlines(), 1):
        for kind, pattern in patterns.items():
            if pattern in line:
                found = re.match(r'(\d{4}-\d\d-\d\dT[0-9:]+Z) \[([0-9,]+)ms\]', line)
                observations.append(dict(kind=kind, line=number,
                    utc=found.group(1) if found else None,
                    elapsed_ms=int(found.group(2).replace(',', '')) if found else None))
    rows.append(dict(log=path.name, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), observations=observations))
result = dict(read_only_original_logs=True, raw_payloads_copied=False,
              stop_trigger='UNKNOWN; native disable order alone does not identify launcher intent', logs=rows)
Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(dict(logs=len(rows), original_logs_unmodified=True, payloads_written=False)))
