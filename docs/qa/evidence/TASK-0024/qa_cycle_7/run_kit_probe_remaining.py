"""QA-only strict Kit wrapper with fail-fast native-assertion evidence capture."""
import json
from pathlib import Path
import psutil
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
KIT = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe")
EXPERIENCE = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit")
LOG_ROOT = Path.home() / ".nvidia-omniverse/logs/Kit/llmpda.sim/0.1"
ASSERTION = "HandleDatabase::release: Precondition failure"
ERROR = re.compile(r"\[Error\]|PROBE_FAILURE|Assertion \(")


def kit_pids():
    return {item.info["pid"] for item in psutil.process_iter(["pid", "name"])
            if (item.info["name"] or "").lower() == "kit.exe"}


def main():
    mode = sys.argv[1]
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid4().hex
    run_dir = OUT / mode / run_id
    run_dir.mkdir(parents=True)
    prior = {p.name for p in LOG_ROOT.glob("*.log")}
    preexisting_kit_pids = kit_pids()
    if mode in ("research_audio", "asset_after_start"):
        # Each run mutates only its own QA package. A native Kit crash cannot leave
        # the approved synthetic WAV broken for the next run.
        extension_root = run_dir / "llm_pda.simulator"
        shutil.copytree(OUT / "package/llm_pda.simulator", extension_root)
    else:
        extension_root = ROOT / "extension/llm_pda.simulator"
    args = [str(KIT), str(EXPERIENCE),
            "--/app/exts/devPaths=" + json.dumps([str(extension_root)]),
            "--enable", "llm_pda.simulator-0.8.0",
            "--/llmPdaTask23/runId=" + run_id,
            "--/llmPdaTask23/evidencePath=" + str(run_dir / "probe_evidence.json"),
            "--/llmPdaTask23/scenePath=" + str(ROOT / "scenes/highway_v4_physics.usda"),
            "--/llmPdaTask23/repoRoot=" + str(ROOT),
            "--/llmPdaTask23/mode=" + mode,
            "--exec", str(OUT / "task_0024_remaining_probe.py")]
    started = datetime.now(timezone.utc)
    stdout_path = run_dir / "kit_stdout.log"
    assertion_detected = False
    timeout = False
    terminated_qa_pid = False
    with stdout_path.open("wb") as stream:
        process = subprocess.Popen(args, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 300
        while process.poll() is None:
            time.sleep(0.5)
            if ASSERTION in stdout_path.read_text(encoding="utf-8", errors="replace"):
                assertion_detected = True
                process.kill()  # The handle is exclusively the process launched above.
                process.wait(timeout=10)
                terminated_qa_pid = True
                break
            if time.monotonic() > deadline:
                timeout = True
                process.kill()
                process.wait(timeout=10)
                terminated_qa_pid = True
                break
        code = process.returncode
    matching = sorted((p for p in LOG_ROOT.glob("*.log") if p.name not in prior
                       and p.stat().st_mtime >= started.timestamp() - 2),
                      key=lambda p: p.stat().st_mtime)
    if matching:
        shutil.copyfile(matching[-1], run_dir / "kit_run.log")
    evidence_path = run_dir / "probe_evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8")) if evidence_path.exists() else None
    kit_text = ((run_dir / "kit_run.log").read_text(encoding="utf-8", errors="replace")
                if matching else "")
    stdout_text = stdout_path.read_text(encoding="utf-8", errors="replace")
    unexpected_errors = [line.strip() for line in (kit_text + "\n" + stdout_text).splitlines()
                         if ERROR.search(line)]
    # A native dialog can appear before its complete text is flushed to the Kit log.
    assertion_detected = assertion_detected or ASSERTION in kit_text
    natural_exit = code == 0 and not timeout and not terminated_qa_pid
    new_kit_pids = sorted(kit_pids() - preexisting_kit_pids)
    status = ("PASS" if natural_exit and evidence and evidence.get("status") == "PASS"
              and matching and not assertion_detected and not unexpected_errors
              and not new_kit_pids else "FAIL")
    wrapper = {"schema": "task_0024_strict_kit_wrapper_v1", "run_id": run_id,
               "mode": mode, "status": status, "kit_process_id": process.pid,
               "exit_code": code, "timed_out": timeout, "natural_exit": natural_exit,
               "assertion_detected": assertion_detected,
               "terminated_qa_pid": terminated_qa_pid,
               "preexisting_kit_pids": sorted(preexisting_kit_pids),
               "residual_new_kit_pids": new_kit_pids,
               "unexpected_error_lines": unexpected_errors[:30],
               "probe_status": evidence.get("status") if evidence else None,
               "extension_root": str(extension_root),
               "kit_log": str(run_dir / "kit_run.log") if matching else None,
               "command": args, "started_utc": started.isoformat(),
               "finished_utc": datetime.now(timezone.utc).isoformat()}
    (run_dir / "wrapper_evidence.json").write_text(json.dumps(wrapper, indent=2) + "\n", encoding="utf-8")
    print(status, run_dir)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
