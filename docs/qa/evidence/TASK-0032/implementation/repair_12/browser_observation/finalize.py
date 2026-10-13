import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cp=json.loads((HERE/'checkpoint-after.json').read_text(encoding='utf-8'))
for name,value in cp['files'].items():assert sha(ROOT/name)==value['sha256']
comparison=json.loads((HERE/'comparison.json').read_text(encoding='utf-8'))
assert comparison['all_exits_zero'] and comparison['unaffected47_unchanged']
report='''# Cycle12 bounded browser control diagnostics

READY_FOR_PRE_QA; historical browser fault remains UNKNOWN. Exactly four approved paths changed; other47 remain byte-exact against the accepted shutdown checkpoint. Source51 checkpoint83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861 remained identical during validation.

Optional v4-only transport observation projects eleven finite fields for setup, first hello/status/catalog attempts, and actual socket loss. Existing wire, deadline, result/rejection, socket cleanup and generation behavior remain unchanged. Later recognized polling/pagination/mutations stay silent, including response-validation failures. Unknown invalid frames retain fixed socket diagnostics. Per-generation12/lifetime24 limits count before callback invocation; two per-generation slots are reserved for actual terminal events. Local disposal/stale callbacks do not fabricate peer closes. Optional callback/clock failures have no control authority.

The existing development-only console sink validates exact own data descriptors, primitive types and enums and emits one fixed-prefix JSON string <=512 UTF8 bytes. It retains the XRView schemas/prefix unchanged. Normal/default routes remain silent; v1-v3 ignore the callback. No identifiers, secrets, URLs, payloads, arbitrary errors, event objects, getters or toJSON output are projected.

All five approved new actual ParticipantApp/InterfaceClient/WssTransport tests pass, using deterministic synthetic validated server frames and ordinary WebSocket boundary shape. Focused15, complete JavaScript49, full Python507, validate_project, validate_usd_paths and build_extension all exit0. Raw command logs, exact diff and before/after hashes are retained here. Full Python took56.906s. The prior91-file control diagnostic seal, QA11 and prior v2/v3/v4 evidence remain exact.

The separately versioned QA observer helper is still being prepared. No native/browser execution or QA/acceptance claim accompanies this source freeze.
'''
(HERE/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=next((ROOT/'docs/tasks/active').glob('TASK-0032*'));raw=manifest.read_bytes();marker=b'## 10. QA record';assert raw.count(marker)==1
addition=('\n### Cycle12 browser-control observation source freeze\n\nREADY_FOR_PRE_QA: exactly wss_transport.js/app.js/app.test.mjs/security.test.mjs changed; other47 exact against d134d429... . Source51 checkpoint83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861. Optional v4-only exact11-field diagnostics,12/generation24/lifetime512bytes, default silence and preserved control semantics. All5 named actual-chain cases pass; focused15/JS49/Python507 and required4 checks all exit0. Prior91 diagnostic/QA11/v2-v4 seals preserved. Historical browser cause UNKNOWN. Separate helper preparation pending; no native/browser execution. Evidence implementation/repair_12/browser_observation/{report.md,results.json,scoped.diff,checkpoint-after.json}.\n\n').encode()
assert b'### Cycle12 browser-control observation source freeze' not in raw
manifest.write_bytes(raw.replace(marker,addition+marker,1))
(HERE/'manifest-append.json').write_text(json.dumps(dict(before_sha256=hashlib.sha256(raw).hexdigest(),after_sha256=sha(manifest),only_section9_append=True),indent=2),encoding='utf-8')
seal={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
(HERE/'sealed_hashes.json').write_text(json.dumps(seal,sort_keys=True,indent=2)+'\n',encoding='utf-8')
print(sha(HERE/'sealed_hashes.json'))
