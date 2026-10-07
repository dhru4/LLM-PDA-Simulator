"""Summarize implementation evidence; independent Pre-QA/QA remain Root-owned."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
checkpoint=OUT/"checkpoint-after-02.json"
data=json.loads(checkpoint.read_text())
comparison=json.loads((OUT/"comparison-02.json").read_text())
results=json.loads((OUT/"results-02.json").read_text())
assert not comparison["changed"] and not comparison["unexpected_tracked"]
assert all(item["exit_code"]==0 for item in results)
digest=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
handoff=dict(status="READY_FOR_PRE_QA",ready_for_qa=False,source_count=len(data["files"]),
             checkpoint=checkpoint.name,checkpoint_sha256=digest,
             source_changed_during_final_run=False,unexpected_tracked_paths=[],
             excluded_preexisting_tracked_paths=[".gitattributes",".gitignore"],
             focused_tests=20,javascript_tests=17,full_python_tests=453,
             commands=results,blockers=[],native_qa="NOT_RUN",preqa="ORCHESTRATOR_PENDING",
             prior_failure="blocker-01.md preserved; resolved by approved R1 config clarification")
(OUT/"handoff.json").write_text(json.dumps(handoff,indent=2)+"\n")
report="""# TASK-0031 implementation handoff

**READY_FOR_PRE_QA.** The R1 implementation and approved explicit-v3 configuration clarification are complete within the exact 21 source paths. Root independently runs the frozen 99-obligation Pre-QA gate; native QA has not been run by Implementation. No commit, push or merge. Baseline remains de8f3f4d84645aa5ed1cfa5752a4c542fef28793 on codex/xr-task-06-lifecycle-controls.

## Behavior and ownership

V3 pins envelope/subprotocol/session and returns correlated exact lifecycle receipts. The existing StudyService remains sole lifecycle authority; all simulator observations/calls remain on the Kit owner/post-update context. V1/v2 schemas/defaults/client behavior and accepted tests remain unchanged. The existing StudyService and ExperimentLogger modifications are additive static factories only; scientific file schemas and runtime/scenario/physics/HMI/Condition behavior are untouched.

The existing logging architecture now supplies a typed operational journal: exclusive random file, bounded writer/tickets/records/attempts/file, flush+fsync acknowledgement, no participant context requirement, no credentials/raw exceptions on wire or journal. Server clocks are sampled at TLS receive completion before parsing/queueing; no synchronization/latency/physical-onset claim. Immutable trusted connection provenance survives permission/replay/wrong-session/rate/TTL/revision/overflow/disconnect/stage-loss cancellations. Intent durability is followed by fresh owner admission, one existing service call, and outcome durability before a durable receipt. A service-success/outcome-disk-failure receipt retains accepted=true and actual state, says audit=failed, closes after its final receipt when deliverable, and latches remote mutation admission closed. It never retries or rolls back. A last admitted journal reservation may complete even when new admission capacity is exhausted.

The owned shutdown stops WSS within its existing five-second bound and drains cancellations/frozen executed outcomes and closes the writer within an additional five seconds without lifecycle calls or further Kit updates. Broken/stuck storage retains failure ownership and incomplete records; no false zero-resource or power-loss immunity claim. Desktop/v1/v2 do not open the audit writer.

## Approved compatibility clarification

The shared load_config(path) default still admits only v1/v2. Strict expected_version=3 requires exact config3. Absent LLMPDA_XR_CONTROL_VERSION retains the accepted one-positional startup loader seam; exact marker3 invokes the explicit keyword pin, and other markers reject. The new lifecycle launcher scopes marker3 around gateway delegation and restores the parent's exact prior value/absence in finally, including exception/dry-run. Auth/TLS/private config checks remain mandatory. New frozen tests cover default/pin/marker/startup/audit-factory/environment restoration without modifying any accepted test.

## Validation

Final run02: 20 focused Python cases PASS (0.574s); all 17 JavaScript cases PASS (the unchanged old 11 plus six lifecycle); full unittest discovery 453 PASS (44.231s). Project validation, USD-path validation and extension build all exit0. Exact commands, runtimes and complete exits are in results-02.json; complete raw logs use *-final-02.log. All before/after source hashes match and no source edits overlapped final validation. All accepted legacy tests ran in the final full suite.

The run01 failure is retained: full453 had exactly one failure because the candidate had widened the old default loader to v3, conflicting with a protected accepted test. Root approved the narrow explicit opt-in clarification; run02 passes the same unchanged test. This occurred before initial QA and consumed no QA repair cycle. No earlier failed log/checkpoint/manifest finding was rewritten.

Prerequisites: Python C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe; Node24 from the installed runtime; existing TLS regression uses installed public websockets12 through XR_GATEWAY_WEBSOCKETS_PATH when needed. The verified local package is C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle. No vendor dependency was changed. New fault tests use only the explicit local CommandAudit.for_tests directory/open/fsync/name/limit injection seam.

No remaining design blocker. Root-owned .gitattributes and preexisting unrelated .gitignore are excluded from the implementation delta. Accepted evidence/tests and unrelated Task2 files were not edited. The external anchor and frozen authority were not modified; run_checks.py validates the independently supplied literal handoff SHA but does not run/generate the Pre-QA gate or derive authority from candidate data.

## Exact source bytes

"""
report+=f"Final checkpoint file SHA-256: `{digest}`.\n\n| Path | SHA-256 | Bytes |\n| --- | --- | ---: |\n"
for path,item in data["files"].items(): report+=f"| {path} | {item['sha256']} | {item['bytes']} |\n"
(OUT/"report.md").write_text(report,encoding="utf-8")
print(json.dumps({"status":handoff["status"],"source_count":len(data["files"]),"checkpoint_sha256":digest}))
