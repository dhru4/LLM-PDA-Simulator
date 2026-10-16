from pathlib import Path
import hashlib
import json

root=Path.cwd()
name='docs/qa/evidence/TASK-0032/qa_cycle_18_post_abort_stable_exit_v1_resume1/package_manifest.json'
path=root/name
expected='9b5c9f6493e896305d47a40943db85dfc050f5c8f41edc960201fa1d82e1f626'
assert hashlib.sha256(path.read_bytes()).hexdigest()==expected
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
baseline=json.loads((external/'task7_preservation_baseline.json').read_text())
assert baseline['files'][name]==expected
record=json.loads(path.read_text())
assert len(record['files'])==42
package=Path(record['path'])
actual={p.relative_to(package).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in package.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
assert actual==record['files'],set(actual)^set(record['files'])
receipt=dict(approved=True,authority='Orchestrator XR8-R1 existing Task7 dependency admission',
    source_manifest=name,source_manifest_expected_sha256=expected,package=record['id'],path=record['path'],folder=record['folder'],files_verified=42,
    action='Append exact existing --ext-folder only after receipt hash and exact42-file bytes check; never resolve/download/upgrade/mutate existing package.',
    new_simulator_or_runtime=False,baseline_changed=False,obligations_changed=False)
(root/'docs/qa/evidence/TASK-0033/orchestrator/renderer_dependency_approval.json').write_text(json.dumps(receipt,indent=2)+'\n')
(external/'renderer_dependency_approval.json').write_text(json.dumps(receipt,indent=2)+'\n')
manifest=root/'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'
text=manifest.read_text().replace('## 9. Implementation record','''Root independently verified existing Task7 scene_view.xr1.0.4 dependency receipt raw SHA256 9b5c9f6493e896305d47a40943db85dfc050f5c8f41edc960201fa1d82e1f626 against external initial baseline and all42 installed package files. Approved exact existing --ext-folder logs/xr-task7-warning-runtime-qa15 appended by new wrapper after immutable receipt/inventory admission, matching successful existing Task7 native launches. No runtime version/dependency change, no new source scope, no package download/patch or old artifact edit. Existing frozen test obligations continue to cover dependency validation.

## 9. Implementation record''')
manifest.write_text(text)
print(json.dumps(receipt))
