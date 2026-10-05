"""Read-only phase-A preservation capture; no native launch or project edit."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[7]
EVIDENCE = Path(__file__).resolve().parent
OLD = Path("D:/ov/kit-app-template")
KERNEL = Path("D:/packman-repo/chk/kit-kernel/110.2.0+feature.windows-x86_64.release")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", str(OLD), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def capture(label):
    protected = json.loads((ROOT / "docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json").read_text())
    prior = json.loads((ROOT / "docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json").read_text())
    mismatches = []
    for row in protected["rows"] + protected["candidate"]:
        path = ROOT / row["path"]
        if sha(path) != row["expected_sha256"]:
            mismatches.append(str(path))
    for row in prior["prior_evidence"]:
        if sha(row["path"]) != row["sha256"]:
            mismatches.append(row["path"])
    assert not mismatches, mismatches
    files = {OLD / name for name in git("ls-files").splitlines()}
    files.update(p for p in (OLD / "source").rglob("*") if p.is_file() and not p.is_symlink())
    for name in ("kit.exe", "carb.dll", "driver-requirements.json", ".packman.sha1"):
        files.add(KERNEL / name)
    for folder in ("kernel", "apps", "extscore", "extsPhysics"):
        files.update(p for p in (KERNEL / folder).rglob("*") if p.is_file()
                     and p.suffix.lower() in {".toml", ".json", ".md", ".kit"})
    rows = [{"path": str(p), "sha256": sha(p), "bytes": p.stat().st_size}
            for p in sorted(files) if p.is_file()]
    links = [{"path": str(p), "target": str(p.readlink())}
             for p in (OLD / "_build").rglob("*") if p.is_symlink()]
    record = {"captured_utc": datetime.now(timezone.utc).isoformat(), "old_checkout": str(OLD),
              "old_head": git("rev-parse", "HEAD"), "old_status": git("status", "--short"),
              "old_runtime_target": str((OLD / "_build/windows-x86_64/release/kit").resolve()),
              "old_hash_scope": "Tracked checkout and local source; linked110.2 root executables/requirements and kernel/apps/core/physics metadata. Shared cache binaries are not exhaustively hashed.",
              "old_rows": rows, "old_links": links, "protected_rows_matched": len(protected["rows"]),
              "candidate_rows_matched": len(protected["candidate"]),
              "prior_task3_evidence_matched": len(prior["prior_evidence"]), "mismatches": mismatches}
    if label == "after":
        before = json.loads((EVIDENCE / "preservation_before.json").read_text())
        for key in ("old_head", "old_status", "old_runtime_target", "old_rows", "old_links"):
            assert before[key] == record[key], key
        record["old_scope_unchanged"] = True
    (EVIDENCE / ("preservation_" + label + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"label": label, "old_files": len(rows), "old_links": len(links),
                      "protected": len(protected["rows"]), "candidate": len(protected["candidate"]),
                      "prior_evidence": len(prior["prior_evidence"]), "mismatches": mismatches}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("label", choices=("before", "after"))
    capture(parser.parse_args().label)
