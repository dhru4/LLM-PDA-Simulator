"""Read-only source receipts and assigned research-section append; no runtime imports."""
import hashlib
import json
from pathlib import Path

root = Path('D:/ov/LLM-PDA-Simulator')
out = root / 'docs/qa/evidence/TASK-0032/research/repair_15'
def sha(data): return hashlib.sha256(data).hexdigest()
def digest(path): return sha(path.read_bytes())
checkpoint = root / 'docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json'
cp = json.loads(checkpoint.read_text(encoding='utf-8'))
differences = [p for p, item in cp['files'].items() if digest(root / p) != item['sha256']]
if differences:
    raise RuntimeError('Source checkpoint differs; do not finalize receipt')
report = out / 'warning_acquisition_design.md'
computer = Path('C:/Users/Dhru/.codex/plugins/cache/openai-bundled/computer-use/26.930.61225')
browser = Path('C:/Users/Dhru/.codex/plugins/cache/openai-curated-remote/browser-use/0.13.10/skills')
documents = [computer / 'skills/computer-use/SKILL.md', computer / 'docs/guidance.md',
             computer / 'docs/api.md', computer / 'docs/confirmations.md',
             browser / 'browser-use/SKILL.md', browser / 'qa/SKILL.md',
             root / 'docs/agents/research_agent.md', root / 'docs/XR_WEBXR_GOVERNANCE.md']
observations = {
    'task_id': 'TASK-0032', 'cumulative_cycle': 15,
    'disposition': 'RECOMMEND_DESIGN_REVIEW; frozen focused capture recipe only',
    'execution_performed': False, 'production_edits': False,
    'report_sha256': digest(report), 'source_checkpoint_sha256': digest(checkpoint),
    'source_count': len(cp['files']), 'source_differences': differences,
    'qa14_seal_sha256': 'b74cc335b4f26dd5e36bcd2f0f08717f551c769215ae2ad4709a25a210cf5346',
    'frozen_authority_sha256': '5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a',
    'read_document_hashes': {str(p): digest(p) for p in documents},
    'native_api': 'sky.get_window_state({window:actualReturnedWindow,include_screenshot:true,include_text:false})',
    'native_contract': 'Documented WGC occluded-window capture; actual target/latency qualification required',
    'browser_api': 'existing managed tab.getScreenshot({emit:false}) -> Uint8Array',
    'browser_api_provenance': 'Root relayed current tool documentation read-only; no capture or new tab/session',
    'capture_order': 'sequential native then browser; no cross-tool synchronization claimed',
    'limits': {'qualification_pairs': 2, 'trial_pairs': 10, 'all_images': 24,
               'image_bytes': 4194304, 'combined_image_bytes': 67108864, 'trial_capture_window_s': 12},
    'timing_limit': 'Do not issue calls after deadline; late in-flight receipt is retained quality failure, not claimed cancellation',
    'source_frame_timestamp': 'NOT_AVAILABLE; host receipts are not media timestamps',
    'native_xr_render_target_capture': 'NOT_ESTABLISHED and not required/promised by this recipe',
    'production_scope': [], 'helper_scope': 'Fixed external capture snippets/receipts and indispensable existing startup/cleanup only',
    'reuse': 'Independent QA dependency verification; no whole-suite repeat or unfinished-gate waiver',
    'new_error_policy': 'Preserve evidence, propose exact issue/repair and stop; no automatic cycle16'
}
obs = out / 'safe-observations.json'
obs.write_text(json.dumps(observations, indent=2) + '\n', encoding='utf-8')
manifest = root / 'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before = manifest.read_bytes()
start = before.index(b'## 7. Research / Solution Design')
end = before.index(b'## 8. Orchestrator design decision', start)
addition = (
    '### Cycle15 owner-approved focused warning acquisition recipe\n\n'
    'Research recommends the minimal frozen QA recipe using actual returned owned Kit Window '
    'and existing managed participant tab. Documented sky WGC window capture supports occlusion; '
    'managed getScreenshot({emit:false}) returns image bytes. Native then browser sequential '
    'pairs, <=2 qualification pairs plus <=10 trial pairs, <=24 total images, <=4MiB each and '
    '<=64MiB combined, <=12s trial capture window. Actual call start/end and tool gaps are '
    'receipts, not synchronized or decoded-source-frame timestamps. Late/unreadable/insufficient '
    'coverage is retained uncertainty/quality failure; no guessed native XR capture API, second '
    'START or automatic16. Existing 3sTOR/4s warning fixture and all51 source artifacts unchanged.\n\n'
    'No production changes or elaborate helper scaffold: freeze external capture snippets, '
    'artifact persistence and indispensable existing admission/cleanup. Independently verify '
    'eligible prior passes for reuse; do not repeat the whole suite or waive unfinished Task7 '
    'gates. Acquisition and any later explicitly reviewed smallest findings repair share '
    'owner-authorized cycle15. No launch, capture, trial, test or production edit in this design. '
    'Report research/repair_15/warning_acquisition_design.md SHA256 ' + digest(report) +
    '; safe-observations.json SHA256 ' + digest(obs) + '. Current51 checkpoint SHA256 ' +
    digest(checkpoint) + ', source differences zero. RECOMMEND_DESIGN_REVIEW.\n\n'
).encode('utf-8')
if manifest.read_bytes() != before:
    raise RuntimeError('Manifest changed; reread before append')
after = before[:end] + addition + before[end:]
manifest.write_bytes(after)
receipt = {'report_sha256': digest(report), 'observations_sha256': digest(obs),
           'manifest_before_sha256': sha(before), 'manifest_after_sha256': sha(after),
           'prefix_before_section7_unchanged': after[:start] == before[:start],
           'sections8_onward_unchanged': after[after.index(b'## 8. Orchestrator design decision', start):] == before[end:],
           'source_count': len(cp['files']), 'source_differences': differences}
(out / 'section7-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps(receipt))
