"""Run required implementation commands with complete retained logs and exits."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
commands=[("validate_project",[sys.executable,"tools/validate_project.py"]),
          ("validate_usd_paths",[sys.executable,"tools/validate_usd_paths.py","scenes/highway_v4_physics.usda"]),
          ("unittest_full",[sys.executable,"-m","unittest","discover","-s","tests","-v"]),
          ("build_extension",[sys.executable,"tools/build_extension.py"])]
results=[]
run_number=sys.argv[1] if len(sys.argv)>1 else "01"
for name,command in commands:
    started=time.monotonic(); log=OUT/(name+"-"+run_number+".log")
    with log.open("w",encoding="utf-8") as stream:
        result=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,text=True)
    record=dict(command=command,exit_code=result.returncode,seconds=round(time.monotonic()-started,3),log=log.name)
    results.append(record); (OUT/("required-results-"+run_number+".json")).write_text(json.dumps(results,indent=2)+"\n")
    print(name,result.returncode,record["seconds"],flush=True)
sys.exit(int(any(record["exit_code"] for record in results)))
