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
prior_path=OUT.parent/'repair_02/checkpoint-after.json'
prior_sha='9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0'
assert hashlib.sha256(prior_path.read_bytes()).hexdigest()==prior_sha
prior=json.loads(prior_path.read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v['sha256'] for p,v in checkpoint['files'].items())
assert re.search(r'^Ran 484 tests ',(OUT/'unittest-final.log').read_text(encoding='utf-8'),re.M)
assert re.search(r'^# tests 33$',(OUT/'javascript-final.log').read_text(encoding='utf-8'),re.M)
assert re.search(r'^# pass 4$',(OUT/'app-final.log').read_text(encoding='utf-8'),re.M)
bodies={'clients/xr_participant/app.js':'app-before.js','clients/xr_participant/tests/app.test.mjs':'test-before.mjs'}
impact=[];diff=''
for path,name in bodies.items():
    data=(OUT/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==prior['files'][path]['sha256']
    diff+=''.join(difflib.unified_diff(data.decode('utf-8').replace('\r\n','\n').splitlines(keepends=True),(ROOT/path).read_text(encoding='utf-8').splitlines(keepends=True),fromfile='before/'+path,tofile='after/'+path))
    impact.append(dict(path=path,before=prior['files'][path],after=checkpoint['files'][path]))
(OUT/'repair.diff').write_text(diff,encoding='utf-8',newline='\n')
(OUT/'scoped-impact.json').write_text(json.dumps(dict(changed=impact,unaffected_count=49,unaffected_unchanged=True),indent=2)+'\n',encoding='utf-8')
regression=[]
for name,code,source in [('app-before-fix.log',1,prior),('app-after-fix.log',0,checkpoint)]:
    log=(OUT/name).read_text(encoding='utf-8')
    assert re.search(r'^# fail '+str(int(code!=0))+r'$',log,re.M)
    regression.append(dict(command=['node','--test','--test-reporter=tap','clients/xr_participant/tests/app.test.mjs'],exit=code,log=name,log_sha256=hashlib.sha256((OUT/name).read_bytes()).hexdigest(),app_sha256=source['files']['clients/xr_participant/app.js']['sha256'],test_sha256=checkpoint['files']['clients/xr_participant/tests/app.test.mjs']['sha256']))
(OUT/'regression.json').write_text(json.dumps(regression,indent=2)+'\n',encoding='utf-8')
rows='\n'.join(f"| {r['name']} | {r['exit']} | {r['seconds']} | `{r['log']}` |" for r in results)
sha=comparison['checkpoint_sha256']
report=f'''# TASK-0032 final automatic repair3 implementation

READY_FOR_PRE_QA: YES. Implementation does not issue a QA verdict.

Exactly two paths changed:
- `clients/xr_participant/app.js`
- `clients/xr_participant/tests/app.test.mjs`

The only production delta binds the two constructor defaults:
`globalThis.setInterval.bind(globalThis)` and
`globalThis.clearInterval.bind(globalThis)`. Explicitly injected functions remain
exactly supplied, with their existing ParticipantApp method-call receiver. Callback,
1000ms period, timer token, polling/read guards, generation, reconnect, disposal,
copy, EXIT, preparation and all simulator/security contracts are unchanged.

The existing frozen reconnect_reset_and_read_budget_never_auto_start test now
exercises the constructor defaults with strict ordinary global timer functions.
No real Node interval is created. The test checks successful ordinary Connect and
catalog, exact delay/callback/token, one live interval after reconnect, polling
through refresh with no mutation, cancellation on dispose and no work from either
recorded callback after disposal. A finally block restores both original globals.
Normal injected functions separately prove unchanged identity and ParticipantApp
receiver. The original reset, pending-connect generation disposal, stale-confirmation
and no-auto-start assertions remain. No new case name or frozen obligation changed.

The same expanded test ran before the production edit:3 passes/1 failure, exit1,
with the explicit successful-Connect assertion seeing Simulator unavailable after
its strict receiver stub threw. After the one-line production edit it passes4/4,
exit0. Both raw logs and exact app/test/log hashes are retained in regression.json.
This is an intentional failing-before regression, not an unrelated repair failure.

## Final validation and seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
{rows}

Focused app4/4, all JS33/33 (17 accepted plus16 Task7), and full Python484/484 pass.
All four required repository commands exited0. Every final command ran freshly on
sealed source; no prior result is relabeled fresh or independently QA-approved.
Before/after51-file checkpoint SHA256: `{sha}`; identical through validation.
All49 unaffected file hashes match repair02 `{prior_sha}`, including both earlier
repairs. scoped-impact.json and repair.diff contain exact before/after source hashes
and the minimal patch. Prior implementation/QA/environment-resume evidence is untouched.

Approved Research design SHA1949087ce1e3b47925d59cbf3aff6778de6bfa42abd09c8265e27ca7c9f09ba4
was verified. Frozen105 and the read-only external trust-complete anchor canonical
SHA5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a remain unchanged.
No native/browser/Computer Use execution, readiness gate, Git, install/trust change,
or unrelated production/config/vendor/scientific edit occurred.

The actual Chrome exception and WSS close cause remain unobserved. The strict Node
fixture demonstrates the approved source/API receiver contract and repair only; it
does not establish the full cause of the earlier browser outcome or prove native
browser, Meta, IWER, hand input, decoded media, or overall Task7 acceptance. Root's
fresh readiness gate and independent remaining QA are required. No implementation
blocker or deviation remains. No source edits follow this final checkpoint.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes();start=raw.index(b'## 9. Implementation record');end=raw.index(b'## 10. QA record',start)
section=raw[start:end];newline='\r\n' if b'\r\n' in section else '\n'
entry=f'''### Automatic repair cycle3 - default browser timer receivers

READY_FOR_PRE_QA: YES. Only clients/xr_participant/app.js and its existing
 tests/app.test.mjs changed under the approved timer-binding design. The production
constructor binds only default setInterval/clearInterval to globalThis. Explicit
injected identities and ParticipantApp receivers remain exact; all existing polling,
generation/reconnect/disposal, copy, EXIT, Prepare and simulator behavior is preserved.

The expanded existing frozen reconnect test fails against original production
(exit1; successful Connect assertion sees unavailable) and passes after the narrow
fix (4/4, exit0). It covers strict default global receivers, exact interval/token,
one live reconnect timer, real fixture refresh, cancellation and no disposed-callback
work, plus exact injected identity/receiver. Original pending-connect disposal stays.
Fresh final app4/4, JS33/33, Python484/484 and all four required commands pass, exit0.
Raw evidence, failing-before/passing-after fingerprints, exact diff and scope impact
are under implementation/repair_03/.

New51-file before/after checkpoint SHA256 `{sha}` remains unchanged across final
validation; all49 other hashes exactly match repair02 `{prior_sha}`. No earlier
implementation, QA, sealed environment continuation or authority artifacts changed.
Actual Chrome exception/WSS close cause remains unobserved; offline contract tests
are not native acceptance. No source changes after seal, no native/browser/gate/Git
or trust actions. Root gate and independent QA remain pending within final cycle3/3.

'''.replace('\n',newline).encode('utf-8')
assert b'### Automatic repair cycle3 - default browser timer receivers' not in section
manifest.write_bytes(raw[:end]+entry+raw[end:])
print(json.dumps(comparison));print(json.dumps(impact,indent=2))
