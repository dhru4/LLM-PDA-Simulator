"""Approved staging only; never invoke a simulator/Meta acceptance run."""
from pathlib import Path
import argparse
import json
import os
import subprocess
from datetime import datetime, timezone

NEW = Path('D:/ov/kit-app-template-llmpda-1103')
OUT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('mode', choices=('help', 'config', 'build'))
mode = parser.parse_args().mode
args = ['cmd.exe', '/d', '/c', str(NEW / 'repo.bat')]
if mode == 'config':
    args += ['--print-resolved-config', 'build', '-r']
elif mode == 'help':
    args += ['build', '--help']
else:
    args += ['build', '-r']
env = os.environ.copy()
env['PM_PACKAGES_ROOT'] = str(NEW / '_verification/packman-isolated')
record = {'started_utc': datetime.now(timezone.utc).isoformat(), 'argv': args,
    'cwd': str(NEW), 'environment_overrides': {'PM_PACKAGES_ROOT': env['PM_PACKAGES_ROOT']},
    'purpose': 'official build staging only, no simulator launch or -u refresh'}
with (OUT / ('checkout_' + mode + '.log')).open('w', encoding='utf-8') as log:
    child = subprocess.Popen(args, cwd=NEW, env=env, stdout=log, stderr=subprocess.STDOUT)
    record['child_pid'] = child.pid
    (OUT / ('checkout_' + mode + '_command.json')).write_text(json.dumps(record, indent=2) + '\n')
    record['exit_code'] = child.wait()
record['ended_utc'] = datetime.now(timezone.utc).isoformat()
(OUT / ('checkout_' + mode + '_command.json')).write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
raise SystemExit(record['exit_code'])
