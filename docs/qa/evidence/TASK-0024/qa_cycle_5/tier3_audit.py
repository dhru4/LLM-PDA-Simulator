"""Independent participant-event and strict-wrapper Tier 3 evidence audit."""
import hashlib
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
PARENT = OUT.parent
MODES = (
    ("qa_cycle_0", "tier2_feature"), ("qa_cycle_0", "tier3_regression"),
    ("qa_cycle_0", "tier3_disabled"), ("qa_cycle_0", "tier3_external"),
    ("qa_cycle_0", "tier3_research"), ("qa_cycle_0", "tier3_update_keep"),
    ("qa_cycle_2", "update_replace"), ("qa_cycle_2", "ui"),
    ("qa_cycle_3", "live"),
    ("qa_cycle_5", "research_audio"), ("qa_cycle_5", "outage"),
    ("qa_cycle_5", "fixed_visual_audio"), ("qa_cycle_5", "fixed_audio_only"),
)


def canonical_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


results = []
payloads = {}
for cycle, mode in MODES:
    runs = list((PARENT / cycle / mode).glob("*/"))
    if len(runs) != 1:
        raise RuntimeError(f"Expected exactly one {cycle}/{mode} run, found {len(runs)}")
    run = runs[0]
    wrapper = json.loads((run / "wrapper_evidence.json").read_text(encoding="utf-8"))
    probe = json.loads((run / "probe_evidence.json").read_text(encoding="utf-8"))
    log = (run / "kit_run.log").read_text(encoding="utf-8", errors="replace")
    kit_errors = [line for line in log.splitlines()
                  if re.search(r"\[Error\]|PROBE_FAILURE|Assertion \(", line)]
    checks = {item["name"]: item["status"] == "PASS" for item in probe["checks"]}
    verdict = (wrapper["status"] == "PASS" and wrapper["exit_code"] == 0
               and probe["status"] == "PASS" and all(checks.values())
               and not kit_errors and not wrapper.get("residual_new_kit_pids"))
    item = {"cycle": cycle, "mode": mode, "run_id": wrapper["run_id"],
            "strict_wrapper_and_probe": verdict, "probe_checks": len(checks),
            "kit_errors": kit_errors[:5], "checks": checks}
    event_paths = list((run / "participant_data").rglob("*_events.json"))
    if event_paths:
        if len(event_paths) != 1:
            raise RuntimeError(f"Ambiguous participant log in {run}")
        payload = json.loads(event_paths[0].read_text(encoding="utf-8"))
        payloads[mode] = payload
        item["participant_event_path"] = str(event_paths[0])
        warnings = [event for event in payload["events"] if event["event_type"] == "warning_plan"]
        item["warning_event_count"] = len(warnings)
        if mode != "ui":
            verdict = verdict and len(warnings) == 1
            if len(warnings) == 1 and mode != "live":
                warning = warnings[0]
                details = warning["details"]
                plan = details["warning_plan"]
                execution = details["execution"]
                hmi = details["hmi_execution"]
                audit = details["preparation"]
                actual = canonical_digest(plan)
                digest_check = (actual == execution["sealed_plan_digest"]
                                == execution["hmi_input_digest"]
                                == execution["hmi_returned_plan_digest"]
                                == audit["plan_digest"]
                                and hmi["warning_plan"] == plan
                                and execution["input_digest_matches_seal"]
                                and execution["returned_plan_matches_input"])
                expected_outcome = ("not_applicable" if not plan["enabled"]
                                    else "execution_complete")
                backend_check = (execution["execution_outcome"] == expected_outcome
                                 and all(execution["backend_status"].get(name) is True
                                         for name in execution["requested_backends"]))
                provenance_check = payload["warning_execution"]["mode"] == "PREPARED"
                item.update({"warning_plan_digest": actual,
                             "revision": execution["revision"],
                             "digest_linkage": digest_check,
                             "backend_truth": backend_check,
                             "prepared_mode_metadata": provenance_check,
                             "execution_outcome": execution["execution_outcome"]})
                verdict = verdict and digest_check and backend_check and provenance_check
            if mode == "live":
                live_check = (payload["warning_execution"]["mode"] == "LIVE_EXTERNAL"
                              and len(warnings) == 1
                              and warnings[0]["details"]["warning_plan"]["message"]["text"]
                              == "QA PREPARED WARNING")
                item["explicit_live_route"] = live_check
                verdict = verdict and live_check
    elif mode != "ui":
        verdict = False
    if mode not in ("live", "ui"):
        provider_free = checks.get("tor_executes_frozen_plan_without_request", False)
        item["provider_free_tor"] = provider_free
        verdict = verdict and provider_free
    item["pass"] = verdict
    results.append(item)

fixed_shape = set(payloads["tier2_feature"]["warning_execution"]) == set(
    payloads["tier3_external"]["warning_execution"])
keep_events = [x for x in payloads["tier3_update_keep"]["events"]
               if x["event_type"] == "warning_update"]
replace_events = [x for x in payloads["update_replace"]["events"]
                  if x["event_type"] == "warning_update"]
keep = (any(x["details"].get("outcome") == "keep" for x in keep_events)
        and next(x for x in results if x["mode"] == "tier3_update_keep")["revision"] == 0)
replace = (any(x["details"].get("outcome") == "replace"
               and x["details"].get("revision") == 1 for x in replace_events)
           and next(x for x in results if x["mode"] == "update_replace")["revision"] == 1)
audio = next(x for x in payloads["research_audio"]["events"] if x["event_type"] == "warning_plan")
audio_check = (audio["details"]["execution"]["backend_status"] == {"approved_audio": True}
               and audio["details"]["hmi_execution"]["selected_audio_sha256"]
               == "963059a6682d16659402204d207e458a5be4adf44f49a3d6d827fdaa066b9296")
outage_probe = next(x for x in results if x["mode"] == "outage")
outage = outage_probe["checks"].get("credential_outage_after_preparation", False)
result = {"schema": "task_0024_cycle_5_tier3_evidence_audit_v1",
          "runs": results, "fixed_personalized_provenance_shape": fixed_shape,
          "typed_keep_no_revision": keep, "typed_replace_revision_one": replace,
          "approved_audio_backend_success": audio_check,
          "prepared_outage_at_start_and_tor": outage}
result["pass"] = (all(item["pass"] for item in results) and fixed_shape and keep and replace
                  and audio_check and outage)
(OUT / "tier3_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "tier3_audit.json")
raise SystemExit(0 if result["pass"] else 1)
