import difflib
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
comparison=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
assert comparison['all_exits_zero'] and comparison['before_after_unchanged'] and len(results)==6
checkpoint=json.loads((OUT/'checkpoint-after.json').read_text(encoding='utf-8'))
prior_path=OUT.parent/'repair_03/checkpoint-after.json'
prior_sha='35ddb73bac4cb70764ef6e50c35dfdb7dce57d6ebbc5cdc0a62b1fe236bd98e7'
assert hashlib.sha256(prior_path.read_bytes()).hexdigest()==prior_sha
prior=json.loads(prior_path.read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v['sha256'] for p,v in checkpoint['files'].items())
assert re.search(r'^Ran 484 tests ',(OUT/'unittest-final.log').read_text(encoding='utf-8'),re.M)
assert re.search(r'^# tests 39$',(OUT/'javascript-final.log').read_text(encoding='utf-8'),re.M)
assert re.search(r'^# pass 18$',(OUT/'focused-final.log').read_text(encoding='utf-8'),re.M)
bodies={'clients/xr_participant/app.js':'app-before.js','clients/xr_participant/media.js':'media-before.js','clients/xr_participant/tests/app.test.mjs':'app-test-before.mjs','clients/xr_participant/tests/media.test.mjs':'media-test-before.mjs','clients/xr_participant/tests/security.test.mjs':'security-test-before.mjs'}
impact=[];diff=''
for path,name in bodies.items():
    data=(OUT/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==prior['files'][path]['sha256']
    diff+=''.join(difflib.unified_diff(data.decode('utf-8').replace('\r\n','\n').splitlines(keepends=True),(ROOT/path).read_text(encoding='utf-8').splitlines(keepends=True),fromfile='before/'+path,tofile='after/'+path))
    impact.append(dict(path=path,before=prior['files'][path],after=checkpoint['files'][path]))
(OUT/'repair.diff').write_text(diff,encoding='utf-8',newline='\n')
(OUT/'scoped-impact.json').write_text(json.dumps(dict(changed=impact,unaffected_count=46,unaffected_unchanged=True),indent=2)+'\n',encoding='utf-8')
rows='\n'.join(f"| {r['name']} | {r['exit']} | {r['seconds']} | `{r['log']}` |" for r in results)
sha=comparison['checkpoint_sha256']
report=f'''# TASK-0032 final cumulative cycle5 implementation

READY_FOR_PRE_QA: YES. No implementation blocker. Actual QA4 XR entry cause remains
UNKNOWN; this handoff is not an acceptance or native capability verdict.

## Exact approved scope

- clients/xr_participant/media.js
- clients/xr_participant/app.js
- clients/xr_participant/tests/media.test.mjs
- clients/xr_participant/tests/app.test.mjs
- clients/xr_participant/tests/security.test.mjs

Root explicitly extended the initial four-path approval to the fifth existing security
test after Implementation reported its blanket console exclusion conflicting with the
approved developer-only diagnostic. Its existing named obligation and URL/storage/cookie/
generic-message exclusions remain. Credential-handling modules still prohibit all console
calls; app.js permits exactly the reviewed finite sink, with independent output checks.
No alternate-spelling workaround, assertion deletion, frozen requirement or anchor change.

## Behavior and evidence limits

Tracking and media rendering require both the public SDK6.1 state Connected and the
current generation's stream-start receipt. Connecting frames continue local input,
per-eye panel rendering and scheduling. There is no fabricated state, connection retry,
media option change, new message channel or lifecycle authority. The exact public state
value is supported by the official versioned SessionState reference retained in
public-state-receipt.json.

XRView retains at most one immutable lastFailure record, reset at the next admitted
user attempt. Fixed stage tokens identify ownership/navigator/factory guards, the
unchanged required-feature request, graphics/reference/layer/panel/origin/SDK/connect/
frame scheduling, or a frame failure. Only allowlisted error names (unknown=>OTHER),
session-created/factory-present booleans and a separate allowlisted cleanup-error name
are retained. The primary name is captured before cleanup, the original thrown entry
error is preserved, and a throwing optional sink cannot replace it. Cleanup detaches
owned references, attempts every remaining release even when one fails, and attempts
session.end despite cleanup failure; the primary error takes precedence. A standalone
leave reports an encountered cleanup/end error rather than retaining owned objects.
Invalidated asynchronous entry completion does not clean up a newer owner or publish
into its diagnostic record. Stale stream/frame callbacks are rejected by generations.

Only the existing trusted bootstrap development_enabled===true selects the local console
sink. False, absent, numeric and string values emit nothing. No UI/copy, raw message,
stack, cause, URL/options, credential, participant identity, pose, storage, network or
study logging was added. Emission is limited to one entry and first frame failure per
generation; no retained history or per-frame log loop. Normal Meta route needs no IWER
for the diagnostic. requestSession remains synchronous before the first await and keeps
exactly immersive-vr plus required local/hand-tracking. No support probe or feature fallback.

The six new named cases cover guard separation; original DOM-style request rejections;
every later entry boundary and cleanup-error precedence/resource release; finite redaction
and throwing sinks; Connecting/Connected/stream-receipt ordering with local panel/input;
and the actual mounted normal-route Connect/Enter handlers with approved safe feedback,
exact opt-in console behavior and no SDK creation after a rejected XR request. Tests also
cover cancellation during request/makeXRCompatible/reference-space waits, old delegates,
late frames, reconnect cleanup and default-timer regressions. Existing frozen tests stay.

## Final validation and seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
{rows}

Focused18/18; all JavaScript39/39 (the previous33 plus six new cases); full Python484/484.
All four required project/USD/unittest/build commands exit0. Every final check ran freshly
on sealed source; no prior result is called PASS_REUSED or presented as native QA. Earlier
focused-01 (17/17) and focused-02 (18/18) logs are retained.

Before/after51-file checkpoint SHA256 `{sha}` stayed identical through final validation.
All46 unaffected hashes match `{prior_sha}`. scoped-impact.json contains exact source
hashes/sizes; repair.diff is the minimal delta from verified preserved prior bodies.
Original repairs, accepted baseline, all prior QA/environment evidence remain untouched.
Only this new implementation evidence and the assigned manifest section9 were written
outside the five scoped source/test files.

Approved Research SHA7266c8395fd88c6b5ab1cab6c06383e7d648be14f7cc038fe7ff53a337c2562c
was verified. Frozen105 and the read-only trust-complete external canonical anchor
SHA5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a remain unchanged.
No browser/native/Computer Use execution, gate, Git, vendor/runtime/security setting,
install or trust change occurred. Original3/3 plus additional2/2, cumulative5, unchanged.

The SDK contract correction does not establish why QA4 displayed XR unavailable. The
actual exception/negotiation cause and supported Chrome/Meta/CloudXR capability remain
unverified. Root's fresh gate and independent remaining native/browser/Meta/IWER/media/
control/edge/confidence QA are required. No source changes follow this sealed handoff.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes();start=raw.index(b'## 9. Implementation record');end=raw.index(b'## 10. QA record',start)
section=raw[start:end];newline='\r\n' if b'\r\n' in section else '\n'
entry=f'''### Final cumulative cycle5 - SDK readiness and bounded diagnostics

READY_FOR_PRE_QA: YES. Changed only participant media.js/app.js and their existing
media.test.mjs/app.test.mjs plus the explicitly Root-approved fifth security.test.mjs.
SDK tracking/render now require public Connected plus current stream receipt; local
input/panel frames continue while connecting. Fixed stage/error/boolean diagnostics
are opt-in only under trusted development_enabled===true, without raw data or new UI.
Primary entry errors and required local+hand-tracking/user activation remain unchanged;
cleanup attempts all owned releases and preserves primary failure over cleanup errors.
No retry, source/runtime/security/vendor/scientific redesign.

Six new contract cases and preserved security assertions pass: focused18/18, totalJS39/39,
Python484/484; all four required commands exit0. Commands/raw logs, exact five-path diff,
hashes/scope, public state receipt and limitations are under implementation/repair_05/.
Before/after51 checkpoint SHA256 `{sha}` unchanged across final checks;46 other hashes
match prior35ddb73bac4cb70764ef6e50c35dfdb7dce57d6ebbc5cdc0a62b1fe236bd98e7 exactly.

Actual QA4 entry cause remains UNKNOWN. Offline checks do not establish browser/Meta/
media acceptance. No native/browser/gate/Git or trust actions; no source edits after
seal. All prior evidence/frozen105/anchor preserved. Counter remains cumulative5
(original3/3 plus additional2/2); Root gate and independent final QA remain required.

'''.replace('\n',newline).encode('utf-8')
assert b'### Final cumulative cycle5 - SDK readiness and bounded diagnostics' not in section
manifest.write_bytes(raw[:end]+entry+raw[end:])
print(json.dumps(comparison));print(json.dumps(impact,indent=2))
