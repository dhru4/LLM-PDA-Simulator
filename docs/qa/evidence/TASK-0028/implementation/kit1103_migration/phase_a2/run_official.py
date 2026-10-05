"""Invoke unchanged official tools with supported child-only isolated cache."""
from pathlib import Path
import argparse
import json
import os
import subprocess
from datetime import datetime, timezone

NEW = Path('D:/ov/kit-app-template-llmpda-1103')
OUT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('mode', choices=('help', 'config', 'precache'))
mode = parser.parse_args().mode
args = ['cmd.exe', '/d', '/c', str(NEW / 'repo.bat')]
if mode == 'config':
    args += ['--print-resolved-config', 'precache_exts', '-c', 'release']
else:
    args += ['precache_exts']
    args += ['--help'] if mode == 'help' else ['-c', 'release', '-u']
env = os.environ.copy()
env['PM_PACKAGES_ROOT'] = str(NEW / '_verification/packman-isolated')
record = {'started_utc': datetime.now(timezone.utc).isoformat(), 'argv': args,
          'cwd': str(NEW), 'env_overrides': {'PM_PACKAGES_ROOT': env['PM_PACKAGES_ROOT']},
          'parent_cache_unchanged': os.environ.get('PM_PACKAGES_ROOT')}
with (OUT / ('isolated_' + mode + '.log')).open('w', encoding='utf-8') as log:
    child = subprocess.Popen(args, cwd=NEW, env=env, stdout=log, stderr=subprocess.STDOUT)
    record['tool_child_pid'] = child.pid
    (OUT / ('isolated_' + mode + '_command.json')).write_text(json.dumps(record, indent=2) + '\n')
    record['exit_code'] = child.wait()
record['ended_utc'] = datetime.now(timezone.utc).isoformat()
(OUT / ('isolated_' + mode + '_command.json')).write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
raise SystemExit(record['exit_code'])
