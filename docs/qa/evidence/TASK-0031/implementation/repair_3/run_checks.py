"""Implementation validation evidence; does not run or modify Pre-QA authority."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[5]
handoff_path=OUT.parents[1]/"orchestrator/frozen_authority_handoff.json"
assert hashlib.sha256(handoff_path.read_bytes()).hexdigest()=="fe1d7d9473b2a32b25f0c08dc70de4e22fdaf577ac991491a598e64620726adf"
scope=json.loads(handoff_path.read_text())["exact_source_scope"]
label=sys.argv[1] if len(sys.argv)>1 else "01"

def checkpoint(phase):
    value=dict(base_commit="de8f3f4d84645aa5ed1cfa5752a4c542fef28793",
               head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
               branch=subprocess.check_output(["git","branch","--show-current"],cwd=ROOT,text=True).strip(),
               files={path:dict(sha256=hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),bytes=(ROOT/path).stat().st_size) for path in scope},
               tracked_changes=subprocess.check_output(["git","diff","--name-only"],cwd=ROOT,text=True).splitlines())
    (OUT/(f"checkpoint-{phase}-{label}.json")).write_text(json.dumps(value,indent=2)+"\n")
    return value

before=checkpoint("before")
focused="import sys,unittest;sys.path.insert(0,'tests');suite=unittest.defaultTestLoader.loadTestsFromNames(['test_xr_lifecycle_receipts','test_xr_command_audit','test_xr_lifecycle_dispatcher','test_xr_lifecycle_session_cleanup']);result=unittest.TextTestRunner(verbosity=2).run(suite);sys.exit(not result.wasSuccessful())"
commands=[("focused",[sys.executable,"-c",focused]),
          ("javascript",[shutil.which("node"),"--test","clients/xr_gateway/tests/gateway.test.mjs","clients/xr_gateway/tests/participant.test.mjs","clients/xr_gateway/tests/lifecycle.test.mjs"]),
          ("validate_project",[sys.executable,"tools/validate_project.py"]),
          ("validate_usd_paths",[sys.executable,"tools/validate_usd_paths.py","scenes/highway_v4_physics.usda"]),
          ("unittest_full",[sys.executable,"-m","unittest","discover","-s","tests","-v"]),
          ("build_extension",[sys.executable,"tools/build_extension.py"])]
results=[]
for name,command in commands:
    start=time.monotonic(); log=OUT/(name+"-final-"+label+".log")
    with log.open("w",encoding="utf-8") as stream:
        result=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,text=True)
    results.append(dict(command=command,exit_code=result.returncode,seconds=round(time.monotonic()-start,3),log=log.name))
    (OUT/("results-"+label+".json")).write_text(json.dumps(results,indent=2)+"\n")
    print(name,result.returncode,results[-1]["seconds"],flush=True)
after=checkpoint("after")
comparison=dict(changed=[path for path in scope if before["files"][path]!=after["files"][path]],
                unexpected_tracked=sorted(set(after["tracked_changes"])-set(scope)-{".gitignore",".gitattributes"}))
(OUT/("comparison-"+label+".json")).write_text(json.dumps(comparison,indent=2)+"\n")
print("source_comparison",comparison,flush=True)
sys.exit(int(bool(comparison["changed"] or comparison["unexpected_tracked"] or any(x["exit_code"] for x in results))))
