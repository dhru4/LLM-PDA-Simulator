"""Bounded QA-only Kit launcher; saves full stdout and Kit log by run ID."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
KIT = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe")
EXPERIENCE = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit")
LOG_ROOT = Path.home() / ".nvidia-omniverse/logs/Kit/llmpda.sim/0.1"


def main():
    mode = sys.argv[1]
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid4().hex
    run_dir = OUT / ({"fixed": "tier2_feature", "external": "tier3_external",
                      "research": "tier3_research", "regression": "tier3_regression",
                      "disabled": "tier3_disabled", "edge_stale": "tier4_stale",
                      "edge_external": "tier4_external",
                      "research_edge": "tier4_research",
                      "asset_edge": "tier4_asset",
                      "ui": "tier3_ui", "update_keep": "tier3_update_keep",
                      "update_replace": "tier3_update_replace",
                      "update_pending": "tier4_update_pending",
                      "update_invalid": "tier4_update_invalid",
                      "update_late": "tier4_update_late"}.get(mode, "tier4_edge")) / run_id
    run_dir.mkdir(parents=True)
    prior = {p.name for p in LOG_ROOT.glob("*.log")}
    args = [str(KIT), str(EXPERIENCE),
            "--/app/exts/devPaths=" + json.dumps([str(ROOT / "extension/llm_pda.simulator")]),
            "--enable", "llm_pda.simulator-0.8.0",
            "--/llmPdaTask23/runId=" + run_id,
            "--/llmPdaTask23/evidencePath=" + str(run_dir / "probe_evidence.json"),
            "--/llmPdaTask23/scenePath=" + str(ROOT / "scenes/highway_v4_physics.usda"),
            "--/llmPdaTask23/repoRoot=" + str(ROOT),
            "--/llmPdaTask23/mode=" + mode,
            "--exec", str(OUT / "task_0023_kit_probe.py")]
    started = datetime.now(timezone.utc)
    timeout = False
    with (run_dir / "kit_stdout.log").open("wb") as stream:
        try:
            result = subprocess.run(args, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=300)
            code = result.returncode
        except subprocess.TimeoutExpired:
            timeout = True
            code = -1
    matching = sorted((p for p in LOG_ROOT.glob("*.log") if p.name not in prior
                       and p.stat().st_mtime >= started.timestamp() - 2),
                      key=lambda p: p.stat().st_mtime)
    if matching:
        shutil.copyfile(matching[-1], run_dir / "kit_run.log")
    evidence_path = run_dir / "probe_evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8")) if evidence_path.exists() else None
    wrapper = {"run_id": run_id, "mode": mode, "status": "PASS" if code == 0 and evidence
               and evidence.get("status") == "PASS" and matching and not timeout else "FAIL",
               "exit_code": code, "timed_out": timeout, "probe_status": evidence.get("status") if evidence else None,
               "kit_log": str(run_dir / "kit_run.log") if matching else None,
               "command": args, "started_utc": started.isoformat()}
    (run_dir / "wrapper_evidence.json").write_text(json.dumps(wrapper, indent=2) + "\n", encoding="utf-8")
    print(wrapper["status"], run_dir)
    return 0 if wrapper["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
