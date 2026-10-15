"""Verified owned stop marker after Computer Use snapshot transport stalled."""
from pathlib import Path
import json,time,sys,shutil
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent/'exe_smoke'
sys.path.insert(0,str(ROOT))
from tools import xr_demo_runtime as runtime
import psutil
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8');RUNS=PRIVATE/'runs'
record=json.loads((OUT/'result.json').read_text());lease=runtime.read_json(RUNS/'launcher.lease.json')
assert lease['run_id']==record['run_id'] and lease['child']['pid']==record['kit_pid']==3808
assert runtime.process_identity(3808)['created']==lease['child']['created']
assert runtime.process_identity(lease['launcher_pid'])['created']==lease['launcher_created']
run=RUNS/lease['run_id'];marker=run/'stop.json'
assert run.resolve().parent==RUNS.resolve() and not marker.exists()
facts={'requested_at':time.time(),'method':'unchanged owned stop.json contract via write_exclusive','UI_Stop':'NOT_EXECUTED','lease':lease,'before_status':runtime.read_json(run/'status.json')}
runtime.write_exclusive(marker,{'run_id':lease['run_id'],'pid':lease['child']['pid']})
deadline=time.monotonic()+60
while time.monotonic()<deadline and (run.exists() or (RUNS/'launcher.lease.json').exists()):time.sleep(.25)
facts['kit_absent']=not psutil.pid_exists(3808)
facts['run_absent']=not run.exists();facts['lease_absent']=not (RUNS/'launcher.lease.json').exists()
facts['remaining_listeners']=[{'port':c.laddr.port,'pid':c.pid} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
facts['gui']=runtime.read_json(Path(record['diagnostic_path']))
logs=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/logs')
facts['preserved_logs']=[]
for log in logs.rglob('*.log'):
    if log.stat().st_mtime>=record['started_at']:
        dest=OUT/('raw-'+log.name)
        if not dest.exists():shutil.copyfile(log,dest)
        facts['preserved_logs'].append(str(dest))
facts['finished_at']=time.time()
with (OUT/'programmatic-cleanup.json').open('x') as f:json.dump(facts,f,indent=2)
print(json.dumps({k:facts[k] for k in ('kit_absent','run_absent','lease_absent','remaining_listeners','preserved_logs')}))
