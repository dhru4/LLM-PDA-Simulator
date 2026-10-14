from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json, pre_qa_obligation_digest

root=Path.cwd()
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
source='d7d791fe50f9b467a613b9a10db7fc0705ad678c'
scope=['tools/xr_demo_hotspot.py','tools/xr_demo_runtime.py','tools/xr_demo_launcher.py','tools/build_xr_demo_exe.py',
       'tests/test_xr_demo_hotspot.py','tests/test_xr_demo_launcher.py','tests/test_xr_demo_packaging.py','docs/XR_DEMO_EXE.md']
obligations=[]
def add(kind,target,**extra):
    obligations.append(dict(requirement_id='XR8-HOTSPOT-%03d'%(len(obligations)+1),verification_type=kind,target=target,required=True,**extra))
for target in scope:add('file_exists',target)
for target in ['discover:tests/test_xr_demo_hotspot.py','discover:tests/test_xr_demo_launcher.py','discover:tests/test_xr_demo_lan.py','discover:tests/test_xr_demo_packaging.py']:add('test_passes',target)
old=json.loads((external/'task34-xr8-lan-preqa-anchor.json').read_text(encoding='utf-8'))
assert sha256_json(old)=='bd5ff79f7ba66072f4b176efcaf6bc39a7d916bd69a33769a232d7b66dc0eef4'
for obligation in old['obligations']:
    if obligation['verification_type']=='path_unchanged':add('path_unchanged',obligation['target'],reference=source)
authority='Orchestrator /root approved XR8-HOTSPOT-R2 2026-10-14; researcher alternative automatic detector scope'
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=obligations)
anchor=dict(schema='llm_pda_pre_qa_anchor_v1',task_id='TASK-0035',task_revision='XR8-HOTSPOT-R2',trust_design_revision='PRE_QA_TRUST_V1',source_commit=source,researcher_approval_reference='XR8-HOTSPOT-ALTERNATIVE-20261014',obligations=obligations)
path=external/'task35-xr8-hotspot-preqa-anchor.json'
with path.open('x',encoding='utf-8') as stream:stream.write(json.dumps(anchor,indent=2)+'\n')
digest=sha256_json(anchor)
text=manifest.read_text(encoding='utf-8');start,end=text.index('### Frozen Pre-QA obligations'),text.index('## 7.')
text=text[:start]+f'''### Frozen Pre-QA obligations

The current continuation is sections14-18. Historical unfrozen manifest is preserved
under orchestrator/hotspot/before_manifest.md; earlier investigation is not QA approval.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `XR8-HOTSPOT-R2`
**pre_qa_source_commit:** `{source}`
**pre_qa_researcher_approval_reference:** `XR8-HOTSPOT-ALTERNATIVE-20261014`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved read-only anchor: {path.as_posix()}
Expected canonical SHA256 independently supplied by Orchestrator: {digest}.
Never regenerate/edit this anchor or derive the expected hash from candidate files.

```json
{json.dumps(record,indent=2)}
```

'''+text[end:]
text=text.replace('**Status:** RESEARCHING','**Status:** READY_FOR_IMPLEMENTATION',1)
text+='''
## 18. Approved alternative hotspot design and exact handoff

**Decision:** APPROVED XR8-HOTSPOT-R2; research/hotspot_design_r2.md.
Current hotspot design supersedes r1's mandatory ICS identity requirement. Use
standard-token fixed hidden Windows PowerShell5 to collect fresh WinRT tethering On,
upstream GUID, current kernel Wi-Fi Direct component/PnP/provider/wireless metadata,
and native plus WinRT address/prefix. Admit exactly one matching Up wireless virtual
candidate with one Preferred usable private IPv4, coherent GUID/index/address/prefix,
not the upstream. Reject zero/multiple candidates, disagreements and invalid/off state.
This joint inference is documented and bounded; no universal private-GUID claim.
No hardcoded host IP/prefix, adapter GUID/index/name selection, metric ranking, ICS,
UAC, network mutator, Ethernet/physical-Wi-Fi fallback or public/private network changes.
Use bounded JSON/timeout, absolute Windows PowerShell5 and existing frozen child
DLL/environment sanitization. Recheck identity/current IP/prefix before native spawn.

Add explicit existing v2 network_mode windows_mobile_hotspot; preserve v1 and v2
dynamic_lan_ipv4 semantics. Reuse unchanged lan.issue_leaf/rewrite_endpoints and
private CA workflow for selected IP SAN/origin/URL. Existing HTTPS/WSS and CloudXR
architecture/bootstrap remain unchanged; no automatic START or live rebind.
Normal launcher stop and subsequent fresh launch are required; no stop during load.

Exact implementation/test/doc allowlist:
'''
text+='\n'.join('- '+p for p in scope)+'\n'
text+='''
Unchanged LAN helper, bootstrap, Task7 source/server/gateway/media/scientific files,
Task33/34 records and raw14,639-file baseline are protected. Administrative scope:
current Task35 manifest/evidence and ignored build/dist. At eventual commit, root
may add narrow nested .gitattributes entries only for Task8 source/evidence to preserve
recorded raw bytes; root .gitattributes and unrelated staged/dirty work stay unchanged.

Implementation runs focused suites, current normal-token detection, real selected-IP
TLS/config admission, all four normal required checks, rebuild with pinned environment
and audited helper collection. Preserve old dist EXE/build receipt in ignored build
before rebuild. No installed EXE/private profile mutation or native app launch by
Implementation. Return READY_FOR_PRE_QA with source/EXE hashes and logs. Root admits
private mode migration/candidate install and runs independently anchored gate.

Independent QA must verify normal-token actual hotspot with Ethernet connected,
native scene/gateway/media readiness, trusted HTTPS/WSS/current URL, original public
enrollment/bootstrap/authenticated control session without trial commands, normal
cleanup and a second fresh packaged launch, plus changed-IP/prefix fixtures. These
are the current requested hotspot/package checks. Physical Quest page/EnterXR/stereo
is not a newly added requirement in the superseding hotspot scope; preserve its
unverified status and do not claim it from local checks or require manual headset
help to complete this host-side scope. CloudXR preservation plus native readiness
does not establish actual media connectivity on Quest. No Task7 revalidation.

Only PRE_QA_READY permits QA; only full current-scope QA PASS permits conditional
commit/push. Stop for manual acceptance afterward; no merge/tag. If manual help is
needed, stop and report. Max3 automatic implementation repairs; QA/test errors uncounted.

**Hotspot Implementation:** PENDING.
**Hotspot QA:** PENDING; repair counter0/3.
'''
manifest.write_text(text,encoding='utf-8')
with (root/'docs/qa/evidence/TASK-0035/orchestrator/hotspot/design_approval.json').open('x',encoding='utf-8') as stream:
    stream.write(json.dumps(dict(scope=scope,source_commit=source,anchor=str(path),expected_anchor_digest=digest),indent=2)+'\n')
print(json.dumps(dict(obligations=len(obligations),expected_anchor_digest=digest)))
