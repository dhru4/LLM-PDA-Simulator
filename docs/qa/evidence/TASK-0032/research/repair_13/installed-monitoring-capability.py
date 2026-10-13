"""Standalone public API capability check; no app or production imports."""
import hashlib, json, sys, time
from pathlib import Path

OUT = Path(__file__).resolve().parent
began = time.perf_counter()
result = {'version': list(sys.version_info[:3]), 'executable': sys.executable,
          'app_or_runtime_imported': False, 'production_imported': False}
m = getattr(sys, 'monitoring', None)
required = ('use_tool_id', 'free_tool_id', 'get_tool', 'get_events',
            'get_local_events', 'set_local_events', 'register_callback')
result['api_available'] = m is not None and all(callable(getattr(m, name, None)) for name in required)
def synthetic():
    return 7
def unrelated():
    return 11
counts = {'start': 0, 'return': 0, 'unexpected_code': 0}
tool = None
callbacks = []
local_enabled = False
name = 'llmpda.task32.research13.capability'
before = []
def on_start(code, _offset):
    counts['start'] += 1
    if code is not synthetic.__code__: counts['unexpected_code'] += 1
def on_return(code, _offset, _ignored):
    counts['return'] += 1
    if code is not synthetic.__code__: counts['unexpected_code'] += 1
try:
    if not result['api_available']: raise RuntimeError('missing_api')
    result['event_constants'] = {key: getattr(m.events, key) for key in ('PY_START', 'PY_RETURN', 'NO_EVENTS')}
    before = [m.get_tool(i) for i in range(6)]
    result['occupied_before'] = [value is not None for value in before]
    for candidate in (3, 4):
        if before[candidate] is None and m.get_events(candidate) == 0:
            m.use_tool_id(candidate, name); tool = candidate; break
    if tool is None: raise RuntimeError('no_clean_tool')
    if m.get_local_events(tool, synthetic.__code__) != 0: raise RuntimeError('stale_local_events')
    for event, callback in ((m.events.PY_START, on_start), (m.events.PY_RETURN, on_return)):
        prior = m.register_callback(tool, event, callback)
        if prior is not None:
            m.register_callback(tool, event, prior)
            raise RuntimeError('stale_callback')
        callbacks.append((event, callback))
    m.set_local_events(tool, synthetic.__code__, m.events.PY_START | m.events.PY_RETURN)
    local_enabled = True
    unrelated(); synthetic()
    result['global_events_zero'] = m.get_events(tool) == 0
    result['local_mask_exact'] = m.get_local_events(tool, synthetic.__code__) == (m.events.PY_START | m.events.PY_RETURN)
    result['counts'] = counts
    result['error_name'] = None
except Exception as error:
    result['error_name'] = type(error).__name__
finally:
    cleanup = True
    if tool is not None:
        if m.get_tool(tool) != name:
            cleanup = False
        else:
            if local_enabled:
                m.set_local_events(tool, synthetic.__code__, 0)
            for event, callback in reversed(callbacks):
                prior = m.register_callback(tool, event, None)
                if prior is not callback:
                    cleanup = False
                    if prior is not None: m.register_callback(tool, event, prior)
            cleanup = cleanup and m.get_local_events(tool, synthetic.__code__) == 0 and m.get_events(tool) == 0
            if cleanup: m.free_tool_id(tool)
            result['tool_released'] = m.get_tool(tool) is None
    result['cleaned'] = cleanup
    result['foreign_tools_unchanged'] = bool(before) and all(m.get_tool(i) == before[i] for i in range(6))
    result['elapsed_ms'] = round((time.perf_counter() - began) * 1000, 3)
    result['passed'] = result.get('error_name') is None and result.get('counts') == {'start': 1, 'return': 1, 'unexpected_code': 0} and result.get('global_events_zero') and result.get('local_mask_exact') and cleanup and result['foreign_tools_unchanged'] and result['elapsed_ms'] < 3000
    result['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT / 'installed-monitoring-capability.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result))
raise SystemExit(0 if result['passed'] else 1)
