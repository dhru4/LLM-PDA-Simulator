"""Seal initial QA evidence without changing production or prior evidence."""
import json
from pathlib import Path
from offline import ROOT,OUT,snapshot,preservation,save,sha,ANCHOR,EXPECTED,q

source=snapshot(); assert not source['mismatches']; save('source_final.json',source)
protected=preservation(); assert not protected['failures']; save('preservation_final.json',protected)
assert q.sha256_json(json.loads(ANCHOR.read_text(encoding='utf-8')))==EXPECTED
before=json.loads((OUT/'runtime_before.json').read_text())
after=json.loads((OUT/'runtime_after_offline.json').read_text());assert before==after
checks=json.loads((OUT/'offline_results.json').read_text());assert len(checks)==5 and all(x['exit']==0 for x in checks)
failure=json.loads((OUT/'viewport_contract_failure.json').read_text());assert failure['passed'] is False
save('cleanup.json',{
    'owned_native_processes_launched':0,'browser_tabs_launched':0,'browser_enrollments':0,
    'native_credentials_created':0,'native_listeners_created':0,'native_stages_opened':0,
    'offline_runner_exit':0,'offline_subprocesses_waited':True,
    'offline_tls_provenance':'Only automated-test temporary TLS fixtures; no native deployment credentials or browser trust enrollment',
    'source_scene_unchanged':True,'trust_store_or_network_changes':False,
    'forced_process_termination':False,'owner_processes_touched':False
})
report='''# TASK-0032 initial independent QA — FAIL

Cycle0 stopped at Tier1. Classification recommendation: **API_ASSUMPTION_ERROR**.

The production default shutdown barrier in `app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py:23` calls `await viewport.next_frame_async()`. The pinned installed `omni.kit.widget.viewport-110.0.0+00c488ae` public `ViewportAPI` defines no such method, superclass or dynamic attribute fallback. Installed `get_active_viewport` documents its return as `ViewportAPI`. Installed viewport utility uses `viewport.usd_context.next_frame_async(viewport, n_frames)` for its own frame wait.

Expected: the default media cleanup path can await real supported render completion. Observed static contract: the method invoked is absent. `MediaOwner.finish_stop` catches this failure and returns False with failed/cleanup_failed; the participant completion callback only releases its active owner after a successful result. This is an installed-source/static finding, not a claim that native shutdown was executed. No production repair was made.

Reproduce the static check with bundled Python and `docs/qa/evidence/TASK-0032/qa_cycle_0/inspect_viewport_contract.py` (exit1). `viewport_contract_failure.json` contains the exact installed and candidate source hashes, method inventory and assertion. Installed API SHA256: `23fc9317020f42e17137ffaafeb9c74f410fbbcc4e4bfcbdacced997b3b493dd`; utility SHA256: `99ec45eca632fdff9e255d37b56f59511e33534297f6f7cec8aa4a7291ef0dd9`.

| Check | Result |
|---|---|
| Independent anchored Pre-QA | READY,105 obligations; full exact approval tuple and candidate equality verified |
| Project validator | exit0 |
| Saved USD paths | exit0 |
| Full Python unittest | exit0,484 tests |
| Deterministic extension build | exit0 |
| Accepted/new JavaScript | exit0,33 tests,0 skipped |
| Installed public API static check | FAIL: default viewport method absent |
| Tier2 minimal native smoke | NOT_EXECUTED: stopped at Tier1 |
| Tier3 native feature/baseline + real browser/IWER/decoded CloudXR media | NOT_EXECUTED: stopped at Tier1 |
| Tier4 security/resource/audit/loss/re-enable edges | NOT_EXECUTED: stopped at Tier1 |

Raw command logs and exact argv/timing are retained in this directory. The command group was already active during static inspection; no native/browser launch followed the failure. Python3.12.14 and Node24.19.0 executable hashes match before/after. This cycle inherits no prior PASS or exception.

All51 source files match Root's checkpoint `5d500ea9f0dd074baea39f9a4c264914303f26196b95816e5090280a68e68262`. Preservation verifies6777 protected tracked files,1052 preexisting untracked files,1381 accepted Task6 raw evidence files and accepted refs. Exact final facts are in `source_final.json` and `preservation_final.json`. Anchor canonical digest remains `5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a`.

No native processes, native listener, stage, deployment credential or browser enrollment was created; no forced exit, owner process action, source repair, trust import, network change or Git mutation occurred. Automated TLS fixtures are unit-test provenance only. Browser-trusted origin/certificate provisioning remains unresolved independently of this failure. Physical headset sensing, optical stereo, wireless quality, comfort and timing remain unclaimed manual limitations.

Recommended route: Research verifies the supported same-context render-completion contract, followed by scoped implementation repair and a fresh anchored QA admission. Required runtime and browser/media coverage remains blocking.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
verdict={
 'task_id':'TASK-0032','cycle':0,'verdict':'FAIL','failed_tier':1,
 'classification_recommendation':'API_ASSUMPTION_ERROR',
 'failed_assertion':'Production render_completion calls next_frame_async on pinned ViewportAPI, which defines no such method',
 'provenance':'installed-source static inspection; no native outcome claimed',
 'automated':{'pre_qa_obligations':105,'python_tests':484,'javascript_tests':33,'javascript_skipped':0,'required_repo_commands_exit':[0,0,0,0]},
 'required_not_executed':['tier2_native_smoke','tier3_full_native_baseline_and_v4_feature','tier3_trusted_browser_production_flow','tier3_synthetic_head_hand_and_decoded_native_cloudxr_stereo','tier4_edge_security_bounds_fault_lifecycle'],
 'source_files_unchanged':51,'protected_counts':protected['counts'],
 'anchor_canonical_sha256':EXPECTED,
 'report_sha256':sha(OUT/'report.md'),'failure_evidence_sha256':sha(OUT/'viewport_contract_failure.json'),
 'cleanup_sha256':sha(OUT/'cleanup.json')
}
save('verdict.json',verdict)
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes(); newline=b'\r\n' if b'\r\n' in raw else b'\n'
marker=b'## 11. Orchestrator routing decision'
assert raw.count(marker)==1
append='''### Initial QA cycle0 — 2026-10-07 — FAIL

Independent anchored Pre-QA105 verified; fresh four repository commands exit0,
Python484 and JavaScript33 pass (zero skips). Tier1 static inspection fails the
production default media cleanup barrier: `media.py:23` calls
`ViewportAPI.next_frame_async()`, absent from the exact pinned installed public
class (no superclass or dynamic attribute fallback). This static contract failure
is not a native execution claim. Recommendation: API_ASSUMPTION_ERROR; Root owns routing.

Strict tier stop: native smoke, full feature/baseline, actual trusted browser/IWER
head/hand plus decoded native CloudXR stereo, and edge/adversarial checks all
NOT_EXECUTED and remain required. No Kit/browser launch, native credentials,
stage/listener, trust/network change or production repair. No previous PASS reused.

Evidence: `docs/qa/evidence/TASK-0032/qa_cycle_0/report.md`, `verdict.json`,
`viewport_contract_failure.json`, raw logs and final source/preservation/cleanup
receipts. All51 source hashes unchanged;6777 protected tracked,1052 preexisting
untracked and1381 accepted Task6 raw evidence files plus refs preserved. The
browser-trusted hostname/certificate question remains separately unresolved.

'''
manifest.write_bytes(raw.replace(marker,append.replace('\n',newline.decode()).encode()+marker))
save('sealed_hashes.json',{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({name:sha(OUT/name) for name in ['report.md','verdict.json','viewport_contract_failure.json','sealed_hashes.json']}))
