"""Repeat the preserved prototype with high-resolution monotonic QPC deadlines."""
import json
from pathlib import Path
import time

OUT=Path(__file__).resolve().parent
clocks={name:vars(time.get_clock_info(name))for name in('time','monotonic','perf_counter')}
(OUT/'clock_resolution.json').write_text(json.dumps(clocks,indent=2)+'\n',encoding='utf8')
source=(OUT/'qualified_acquisition_prototype.py').read_text(encoding='utf8')
source=source.replace('time.monotonic()', 'time.perf_counter()')
source=source.replace("'synthetic-qualified-'", "'synthetic-qualified-perf-'")
source=source.replace("'qualified_acquisition_prototype.json'", "'qualified_acquisition_perf_probe.json'")
assert "time.monotonic()" not in source
exec(compile(source,str(Path(__file__).resolve()),'exec'),{'__file__':str(Path(__file__).resolve()),'__name__':'__main__'})
