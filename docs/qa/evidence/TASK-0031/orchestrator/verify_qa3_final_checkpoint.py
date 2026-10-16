"""Read-only stop-point verification; never executes QA or changes authority."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
BASE = ROOT / "docs/qa/evidence/TASK-0031"
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

HELD = {
    "qa_cycle_3/report.md": "7d2cb33373ba0d1c7d514f9cd928d2e7a90a588dbf0639954195155632b9c5ac",
    "qa_cycle_3/verdict.json": "c2405dd007e4d931a5213a6225c256468ef61ddaad1b375a2b0cb547a2b9131f",
    "qa_cycle_3/phase_checkpoint_final.json": "f01373014d7699aca806e706ad1877fb4e8e76bf4578a0ae69d985fd0d8fc5fa",
    "qa_cycle_3/phase_checkpoint_final_compatibility.json": "6f0b5000c331dadfc8ebe77b4042025532f09b062fd20348e833563c7a562e4c",
    "implementation/repair_3/checkpoint-after-01.json": "ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9",
    "orchestrator/owner_resume_historical_evidence_checkpoint.json": "9ae47fd636f41dccfa4e3955031d1791c4400d366e00de79cfe55317d5155f57",
    "orchestrator/repair_2_historical_checkpoint.json": "cdfe9f72de9784dfbe00b45f59fb786b8a2769b8f2f28bc1d38ba1f0848d5b63",
    "orchestrator/repair_3_historical_checkpoint.json": "217ff292f8da83b142bb67303eafee8b00e0659a24902d8818e7d89d4002d77e",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


for rel, expected in HELD.items():
    assert sha(BASE / rel) == expected, rel
history_count = 0
for name in ("owner_resume_historical_evidence_checkpoint.json", "repair_2_historical_checkpoint.json", "repair_3_historical_checkpoint.json"):
    data = json.loads((BASE / "orchestrator" / name).read_text())
    for rel, expected in data["files"].items():
        assert sha(ROOT / rel) == expected, rel
    history_count += len(data["files"])
source = json.loads((BASE / "implementation/repair_3/checkpoint-after-01.json").read_text())
assert len(source["files"]) == 21
for rel, record in source["files"].items():
    data = (ROOT / rel).read_bytes()
    assert hashlib.sha256(data).hexdigest() == record["sha256"] and len(data) == record["bytes"], rel

verified = []
for name in ("phase_checkpoint_final.json", "phase_checkpoint_final_compatibility.json"):
    checkpoint = q.load_checkpoint(BASE / "qa_cycle_3" / name)
    evidence, helpers, references = set(), set(), set()
    for check in checkpoint["checks"]:
        for rel, expected in check["evidence_sha256"].items():
            path = (ROOT / rel).resolve()
            assert path.is_relative_to(ROOT) and sha(path) == expected, rel
            evidence.add(rel)
        for rel, expected in check["helper_sha256"].items():
            path = (BASE / "qa_cycle_3" / rel).resolve()
            assert path.is_relative_to(ROOT) and sha(path) == expected, rel
            helpers.add(rel)
        for entry in check["reference"]["files"]:
            path = (ROOT / entry["path"]).resolve()
            assert path.is_relative_to(ROOT) and sha(path) == entry["sha256"], entry["path"]
            references.add(entry["path"])
    verified.append({"checkpoint": name, "sha256": sha(BASE / "qa_cycle_3" / name),
                     "overall_verdict": checkpoint["overall_verdict"],
                     "checks": [{"id": check["check_id"], "status": check["status"], "valid": check["valid"]} for check in checkpoint["checks"]],
                     "evidence_files_verified": len(evidence), "helpers_verified": len(helpers), "references_verified": len(references)})

anchor = json.loads(Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task31-xr6-preqa-anchor.json").read_text())
assert q.sha256_json(anchor) == "2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f"
record = q.parse_pre_qa_manifest(ROOT / "docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md")
assert not q.validate_pre_qa_record(record)
for field in ("task_id", "task_revision", "source_commit", "researcher_approval_reference", "obligations"):
    assert record[field] == anchor[field], field
verdict = json.loads((BASE / "qa_cycle_3/verdict.json").read_text())
assert verdict["verdict"] == "FAIL" and verdict["classification_recommendation"] == "TEST_ERROR"
cleanup = json.loads((BASE / "qa_cycle_3/final_cleanup_compatibility.json").read_text())
assert cleanup["result"] == "PASS"
result = {"passed": True, "verification_only_no_tests_executed": True,
          "task_state": "HUMAN_REVIEW_REQUIRED", "qa_verdict": "FAIL", "repair_cycles": "3/3",
          "source_files_verified": 21, "historical_snapshot_entries_verified": history_count,
          "frozen_obligations_unchanged": len(record["obligations"]), "checkpoints": verified,
          "required_not_executed": verdict["required_not_executed"], "qa_cleanup_record": "PASS"}
output = Path(sys.argv[1]).resolve()
assert output.is_relative_to(Path(__file__).resolve().parent) and not output.exists()
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result))
