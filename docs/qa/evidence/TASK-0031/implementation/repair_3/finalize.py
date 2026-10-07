"""Seal implementation evidence and append only the assigned manifest section."""
import difflib
import hashlib
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[5]
checkpoint = json.loads((OUT / "checkpoint-after-01.json").read_text())
before = json.loads((OUT / "checkpoint-repair-base.json").read_text())
results = json.loads((OUT / "results-01.json").read_text())
comparison = json.loads((OUT / "comparison-01.json").read_text())
assert not comparison["changed"] and not comparison["unexpected_tracked"]
assert all(row["exit_code"] == 0 for row in results)
changed = [name for name, value in checkpoint["files"].items() if before[name] != value]
expected = [
    "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
    "extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py",
    "docs/XR_LIFECYCLE_CONTROLS.md",
    "tests/test_xr_lifecycle_session_cleanup.py",
]
assert set(changed) == set(expected)
diff = []
for name in changed:
    old = (OUT / "source_before" / name).read_text().splitlines(keepends=True)
    new = (ROOT / name).read_text().splitlines(keepends=True)
    diff.extend(difflib.unified_diff(old, new, fromfile="repair-base/" + name, tofile="repair-3/" + name))
(OUT / "repair.diff").write_text("".join(diff), encoding="utf-8")
digest = hashlib.sha256((OUT / "checkpoint-after-01.json").read_bytes()).hexdigest()
full = (OUT / "unittest_full-final-01.log").read_text()
count, seconds = re.search(r"Ran (\d+) tests in ([0-9.]+)s", full).groups()
assert count == "453"
report = f"""# TASK-0031 repair3 implementation handoff

READY_FOR_PRE_QA: YES. Root's independent gate and QA3 remain pending. This is the approved final repair3/3 ownership correction, not a native QA verdict or an extra repair cycle.

Implemented Research repair_3-ownership-review.md (Root-approved SHA256 93a218ab33494fdfa8d488eb392a74f08df3eacdbf3d7790f0c3486d547986da) and Root's narrow legacy SDK compatibility clarification. One typed owner/token/disposition slot lives in the existing new xr_command_audit.py and survives same-module reload. Public transient Carbonite settings at /exts/llmpda.xr.gateway/internal/auditOwnership anchor ownership across core/gateway eviction. Claim uses absent check, set_default_string, exact readback before any journal/server/subscription. The bounded ASCII marker contains only random claim and active/quarantined disposition. Fresh registry rejects an orphan marker without adoption or deletion.

GatewayOwner expands cleanup to journal/factory/dispatcher construction and retains failed resources/provenance. Same-owner matching active claim plus proven clean drain, successful exact-leaf destruction and absence readback are required to release. Failed/prior-quarantined cleanup cannot reopen even after threads exit. Wrong-owner/token/context, malformed or mismatched marker, native acquisition/read/write/delete failures deny replacement. Quarantine restores the marker after an unconfirmed deletion when the public interface permits it; an existing active marker remains blocking if quarantine update fails. No force-clear API, profile/persistent settings edits, additional subscriptions, private interfaces, second service/lifecycle or scientific changes.

Cold genuinely SDK-absent offline v1/v2 composition remains audit-free without a prior native interface or retained slot. Importable native binding/interface errors fail closed for every profile. V3 always requires its public native anchor: no in-memory production fallback. Public isolated test seam XrAuditOwnership.for_tests(settings) is passed explicitly to GatewayOwner(ownership_store=...). Production uses xr_audit_owner_store(); local xr_audit_owner_status() exposes owner/claim/disposition for independent diagnostics, never wire data.

## Exact repair delta

"""
for name in changed:
    report += f"- `{name}`: `{checkpoint['files'][name]['sha256']}`\n"
report += f"""
All21 current source hashes/lengths are in checkpoint-before-01.json and checkpoint-after-01.json; they match exactly. Final checkpoint file SHA256: `{digest}`. Original pre-repair21 bytes are retained in source_before/ and checkpoint-repair-base.json. repair.diff is the exact four-file repair delta; comparison-01.json has zero unexpected tracked changes. Other17 source bytes, lifecycle/dispatcher semantics, all accepted tests/evidence and original implementation/QA0/1/2 checkpoints remain untouched. Root's authority/99 obligations/anchor and task-aware QA map/runtime receipts were neither modified nor regenerated. Changed gateway/core fingerprints invalidate affected prior checks; Implementation does not claim PASS_REUSED.

## Executed validation

All final commands exited0; exact invocations, timings and logs are in results-01.json:

- Frozen focused20 cases in four suites:20 PASS. Existing named cleanup cases strengthened for failure retention, partial constructors, unconsumed tickets, matching/wrong claim, owner context, read/write/delete/readback failure, same-module reload/fresh module eviction, orphan marker, cold SDK compatibility/native mandatory v3 and three clean owner cycles.
- All three JavaScript suites, old/new:17 PASS.
- python tools/validate_project.py:PASS.
- python tools/validate_usd_paths.py scenes/highway_v4_physics.usda:PASS.
- python -m unittest discover -s tests -v:{count} PASS, {seconds}s; accepted legacy tests ran unchanged.
- python tools/build_extension.py:PASS.

Pinned package access/local TLS test authorization used for the final run. Runtime: Python3.12 primary runtime, Node24 primary runtime; XR_GATEWAY_WEBSOCKETS_PATH=C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle. No source edit overlapped these checks.

Development focused invocation01 failed during import due to a dataclass decorator name; its original traceback is preserved in focused-development-01.log. Corrected to the module's existing imported dataclass symbol; focused-development-02.log20 PASS and final run01 above independently passes. This implementation-stage correction did not start a QA cycle. No remaining DESIGN_BLOCKER, no native execution/gate, commit, push or merge.
"""
(OUT / "report.md").write_text(report, encoding="utf-8")
handoff = dict(status="READY_FOR_PRE_QA", repair_cycle=3, checkpoint_sha256=digest,
               checkpoint="checkpoint-after-01.json", changed=changed,
               results=results, source_comparison=comparison, native_qa="NOT_RUN",
               independent_gate="ROOT_PENDING", blockers=[])
(OUT / "handoff.json").write_text(json.dumps(handoff, indent=2) + "\n")

# Read latest bytes immediately before the append. Preserve every other section
# and all existing mixed-newline bytes, including concurrent Root additions.
manifest = ROOT / "docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md"
raw = manifest.read_bytes()
heading = b"### Implementation repair3 - app-lifetime audit ownership"
assert heading not in raw
insertion = raw.index(b"## 10.", raw.index(b"## 9."))
note = f"""### Implementation repair3 - app-lifetime audit ownership

**Implementation Agent status: READY_FOR_PRE_QA.** Final automatic repair3/3 implements Root-approved repair_3-ownership-review.md and the narrow SDK-free legacy clarification. Four repair-delta files only: gateway extension.py, existing new core xr_command_audit.py, tests/test_xr_lifecycle_session_cleanup.py and docs/XR_LIFECYCLE_CONTROLS.md. Exact diff/source hashes and full explanation: docs/qa/evidence/TASK-0031/implementation/repair_3/report.md, repair.diff, checkpoint-repair-base.json and checkpoint-after-01.json. Final21-file checkpoint SHA256 `{digest}`; before/after validation bytes match, with zero unexpected tracked changes.

The bounded typed owner slot plus fixed transient public Carbonite settings claim closes fresh-module/core-table eviction admission. Claim/readback precedes all v3 journal/network/subscription resources; same-owner unquarantined proven clean drain and confirmed marker absence alone release it. Failed/incomplete/prior-quarantined cleanup remains retained, and malformed/mismatched/orphaned settings fail closed. Expanded partial constructor cleanup includes factory/dispatcher; no borrowed service shutdown, science/lifecycle semantics, accepted tests or protocol/default changes. Cold genuinely SDK-absent offline legacy composition remains audit-free; native binding/interface errors fail closed, and v3 has no in-memory fallback. Explicit isolated test stores do not clear production claims.

Fresh final run01 results, all exit0: focused20 PASS; old/new JS17 PASS; project validator PASS; USD paths validator PASS; full unittest453 PASS ({seconds}s); extension build PASS. results-01.json contains exact commands/timings and all logs are retained. Initial development import-name failure and corrected20-case rerun are preserved separately. No source edit overlapped final checks. All prior run01/run02/85ca31 checkpoint, QA0/1/2 artifacts, task-aware dependency map/runtime receipts and frozen99 authority remain unchanged. Changed ownership fingerprints require independent checkpoint impact evaluation; no PASS_REUSED claim.

No remaining blocker. No native QA/gate, Git commit/push/merge or researcher-ready claim. `READY_FOR_PRE_QA: YES`; Root's independently anchored gate and independent QA3 remain required. This is the same final cycle3/3.

""".encode("utf-8")
manifest.write_bytes(raw[:insertion] + note + raw[insertion:])
print(json.dumps(dict(checkpoint_sha256=digest, changed=changed, full_tests=int(count), full_seconds=seconds)))
