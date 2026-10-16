from pathlib import Path
import hashlib,json,subprocess
root=Path.cwd();out=Path(__file__).resolve().parent
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
with (out/'manifest_before_cycle4.md').open('xb') as stream:stream.write(manifest.read_bytes())
sources={}
for name in ('tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','docs/XR_DEMO_EXE.md'):
    raw=(root/name).read_bytes();dest=out/'before'/name;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as stream:stream.write(raw)
    sources[name]=hashlib.sha256(raw).hexdigest()
assert hashlib.sha256(Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe').read_bytes()).hexdigest()=='e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2'
record=dict(explicit_authorization='One additional cycle; research unexpected shutdown cause, then fix it',cumulative_cycle=4,additional_cycles_authorized=1,initial_capture_qa_excluded=True,qa_harness_errors_excluded=True,source_sha256=sources,exe_sha256='e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2',HEAD=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
with (out/'authorization.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(record,indent=2)+'\n')
text=manifest.read_text(encoding='utf8').replace('**Status:** HUMAN_REVIEW_REQUIRED','**Status:** RESEARCHING',1)
text+='''
## 35. Explicit additional cycle4 — causal unexpected-shutdown investigation

Researcher: "i authorize one more additinal cycle . focus on the unexpted shutdown
and reseach what caused it. than fix that". This explicitly releases section34's
stop for ONE additional cycle, cumulative repair4. It does not reset a three-repair
budget. Initial log/data capture QA and harness errors remain excluded. Preserve
repair3 FAIL, all sources/EXE hashes, snapshots and prior XR/Task7 evidence.

Investigate the exact runtime.read_status rejection behind observed status_invalid
before changing production. Near-time external status was valid; investigate open/
read/parse/identity/schema/time and Windows publication interaction from code and
source-faithful disposable bounded probes. Do not assume expiry, stale status, user
Stop, Task7 or CloudXR cause. Research is read-only production and may not launch
native or change private/network state. Only if existing evidence cannot identify
the cause may root approve a minimal existing-receipt causal diagnostic and anchored
capture; no UI/newlogger/policy workaround. Freeze exact remedy scope/obligations
before Implementation, then focused validation, rootPreQA and independentQA.

Only unexpected shutdown and directly necessary reliability changes are in scope;
no feature, alternate transport, USB, DNS, science/USD/physics/Task7 change, TLS
bypass, blind retry or health/expiry relaxation. Same existing branch/task. No new
actual repair beyond this cycle4 without explicit approval. Conditional exact-scope
commit/push requires currentQA PASS, then stop manualacceptance; no merge/tag.
Older repair3 anchor remains historical, not authorization for new implementation.
Current source/EXE before-copy and authorization recorded under
orchestrator/restart_repair4_20261014. QA completes repair3 final evidence only.
'''
manifest.write_text(text,encoding='utf8')
print(json.dumps(record))
