"""QA-only runtime probe executed inside the LLM-PDA Kit application.

This file deliberately uses public Kit services and does not import or alter the
simulator implementation.  The outer PowerShell runner supplies all paths through
temporary command-line settings and validates the resulting Kit log.
"""
from __future__ import annotations

import asyncio
import json
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

import carb
import carb.settings
import omni.kit.app
import omni.timeline
import omni.usd


SCHEMA = "llm_pda_kit_runtime_probe_v1"
EXTENSION_NAME = "llm_pda.simulator"
RUN_MARKER = "LLM_PDA_QA RUN_START"
END_MARKER = "LLM_PDA_QA RUN_END"
EXPECTED_ERROR_MARKER = "LLM_PDA_QA_EXPECTED_ERROR"
REQUIRED_PRIMS = (
    "/World/WizardVehicle1/Vehicle",
    "/World/WizardVehicle1/Vehicle/DriverCamera",
    "/World/WizardVehicle1/Vehicle/SimulatorCabin",
    "/World/WizardVehicle1/Vehicle/ChassisCollision",
    "/World/DrivingDemo/CenterFrontVehicle",
    "/World/DrivingDemo/LeftFrontVehicle",
    "/World/DrivingDemo/LeftRearVehicle",
    "/World/DrivingDemo/RightFrontVehicle",
    "/World/DrivingDemo/RightRearVehicle",
)
REQUIRED_CHECKS = (
    "application_identity",
    "scene_open",
    "stage_identifier",
    "required_prims",
    "extension_enabled",
    "repository_extension_selected",
    "simulation_play",
    "simulation_stop",
    "scene_reopen_reset",
    "post_reset_state",
)


class ProbeFailure(RuntimeError):
    """A required runtime observation did not pass."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _setting(settings: Any, path: str) -> str:
    value = settings.get_as_string(path)
    if not value:
        raise ProbeFailure(f"Required Kit setting is empty: {path}")
    return value


def _local_path(value: str) -> Path:
    parsed = urlparse(value)
    if parsed.scheme.lower() == "file":
        value = unquote(parsed.path)
        if parsed.netloc:
            value = f"//{parsed.netloc}{value}"
        elif os.name == "nt" and value.startswith("/"):
            value = value[1:]
    return Path(value).resolve()


def _async_result_succeeded(result: Any) -> bool:
    if isinstance(result, tuple):
        return bool(result and result[0])
    return bool(result)


def _safe_call(target: Any, name: str) -> Any:
    method = getattr(target, name, None)
    if not callable(method):
        return None
    try:
        return method()
    except Exception as exc:  # identity evidence must not hide API variation
        return f"UNAVAILABLE: {type(exc).__name__}: {exc}"


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return str(value)


def _write_evidence(path: Path, evidence: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(temporary, path)


def _record(
    evidence: dict[str, Any],
    name: str,
    passed: bool,
    expected: Any,
    observed: Any,
) -> None:
    evidence["checks"].append(
        {
            "name": name,
            "status": "PASS" if passed else "FAIL",
            "expected": _jsonable(expected),
            "observed": _jsonable(observed),
            "timestamp_utc": _utc_now(),
        }
    )
    if not passed:
        raise ProbeFailure(f"{name} failed: observed={observed!r}")


async def _updates(app: Any, count: int = 3) -> None:
    for _ in range(count):
        await app.next_update_async()


def _stage_observation(stage: Any) -> dict[str, Any]:
    root_identifier = stage.GetRootLayer().identifier if stage else None
    prims = {
        prim_path: bool(stage and stage.GetPrimAtPath(prim_path).IsValid())
        for prim_path in REQUIRED_PRIMS
    }
    return {"root_layer_identifier": root_identifier, "required_prims": prims}


def _extension_version(extension_dict: Any) -> Any:
    if not isinstance(extension_dict, dict):
        return None
    package = extension_dict.get("package")
    if isinstance(package, dict):
        return package.get("version")
    return extension_dict.get("version")


async def _run() -> None:
    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    run_id = settings.get_as_string("/llmPdaQa/runId") or "missing-run-id"
    evidence_path_text = settings.get_as_string("/llmPdaQa/evidencePath")
    evidence_path = Path(evidence_path_text) if evidence_path_text else None
    evidence: dict[str, Any] = {
        "schema": SCHEMA,
        "run_id": run_id,
        "started_utc": _utc_now(),
        "finished_utc": None,
        "status": "RUNNING",
        "required_checks": list(REQUIRED_CHECKS),
        "checks": [],
        "exception": None,
        "shutdown_requested": False,
    }
    exit_code = 1

    carb.log_info(f"{RUN_MARKER} run_id={run_id}")
    try:
        if evidence_path is None:
            raise ProbeFailure("Missing /llmPdaQa/evidencePath")
        scene_path = _local_path(_setting(settings, "/llmPdaQa/scenePath"))
        expected_extension_root = _local_path(_setting(settings, "/llmPdaQa/extensionRoot"))

        await _updates(app, 5)
        identity = {
            "app_name": _safe_call(app, "get_app_name"),
            "app_version": _safe_call(app, "get_app_version"),
            "kit_version": _safe_call(app, "get_kit_version"),
            "build_version": _safe_call(app, "get_build_version"),
            "app_filename": _safe_call(app, "get_app_filename"),
            "settings_app_name": settings.get_as_string("/app/name"),
            "settings_app_version": settings.get_as_string("/app/version"),
        }
        evidence["application_identity"] = identity
        identity_present = any(
            value and not str(value).startswith("UNAVAILABLE:") for value in identity.values()
        )
        _record(evidence, "application_identity", identity_present, "non-empty Kit identity", identity)

        usd_context = omni.usd.get_context()
        open_result = await usd_context.open_stage_async(str(scene_path))
        _record(evidence, "scene_open", _async_result_succeeded(open_result), True, open_result)
        await _updates(app, 5)
        stage = usd_context.get_stage()
        observation = _stage_observation(stage)
        try:
            opened_path = _local_path(str(observation["root_layer_identifier"]))
        except Exception:
            opened_path = None
        _record(evidence, "stage_identifier", opened_path == scene_path, str(scene_path), observation)
        _record(
            evidence,
            "required_prims",
            all(observation["required_prims"].values()),
            list(REQUIRED_PRIMS),
            observation["required_prims"],
        )
        evidence["stage_before_reset"] = observation

        extension_manager = app.get_extension_manager()
        extension_manager.set_extension_enabled_immediate(EXTENSION_NAME, True)
        await _updates(app, 5)
        enabled = bool(extension_manager.is_extension_enabled(EXTENSION_NAME))
        enabled_id = extension_manager.get_enabled_extension_id(EXTENSION_NAME)
        extension_dict = extension_manager.get_extension_dict(enabled_id) if enabled_id else None
        resolved_path_text = extension_manager.get_extension_path(enabled_id) if enabled_id else None
        resolved_path = _local_path(resolved_path_text) if resolved_path_text else None
        extension_observation = {
            "name": EXTENSION_NAME,
            "enabled": enabled,
            "enabled_id": enabled_id,
            "resolved_path": str(resolved_path) if resolved_path else None,
            "expected_path": str(expected_extension_root),
            "version": _extension_version(extension_dict),
        }
        evidence["extension"] = extension_observation
        _record(evidence, "extension_enabled", enabled and bool(enabled_id), True, extension_observation)
        _record(
            evidence,
            "repository_extension_selected",
            resolved_path == expected_extension_root,
            str(expected_extension_root),
            extension_observation,
        )

        timeline = omni.timeline.get_timeline_interface()
        timeline.stop()
        await _updates(app, 3)
        start_time = float(timeline.get_current_time())
        timeline.play()
        samples = []
        for _ in range(30):
            await app.next_update_async()
            samples.append(
                {
                    "playing": bool(timeline.is_playing()),
                    "time": float(timeline.get_current_time()),
                }
            )
        advanced_time = max(sample["time"] for sample in samples) if samples else start_time
        _record(
            evidence,
            "simulation_play",
            any(sample["playing"] for sample in samples) and advanced_time > start_time,
            "playing observed and timeline time advanced",
            {"start_time": start_time, "max_time": advanced_time, "samples": samples},
        )
        timeline.stop()
        await _updates(app, 3)
        stop_observation = {
            "playing": bool(timeline.is_playing()),
            "time": float(timeline.get_current_time()),
        }
        evidence["timeline"] = {
            "start_time": start_time,
            "max_play_time": advanced_time,
            "stopped": stop_observation,
        }
        _record(evidence, "simulation_stop", not stop_observation["playing"], False, stop_observation)

        reopen_result = await usd_context.reopen_stage_async()
        _record(evidence, "scene_reopen_reset", _async_result_succeeded(reopen_result), True, reopen_result)
        await _updates(app, 5)
        reset_observation = _stage_observation(usd_context.get_stage())
        reset_observation["timeline_playing"] = bool(timeline.is_playing())
        reset_observation["timeline_time"] = float(timeline.get_current_time())
        evidence["stage_after_reset"] = reset_observation
        reset_root = _local_path(str(reset_observation["root_layer_identifier"]))
        reset_ok = (
            reset_root == scene_path
            and all(reset_observation["required_prims"].values())
            and not reset_observation["timeline_playing"]
        )
        _record(
            evidence,
            "post_reset_state",
            reset_ok,
            "same stage, all required prims, stopped timeline",
            reset_observation,
        )

        carb.log_error(f"{EXPECTED_ERROR_MARKER} run_id={run_id}")
        evidence["expected_error_marker_emitted"] = True
        await _updates(app, 2)
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        }
        carb.log_error(f"LLM_PDA_QA PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        evidence["finished_utc"] = _utc_now()
        evidence["shutdown_requested"] = True
        if evidence_path is not None:
            try:
                _write_evidence(evidence_path, evidence)
            except Exception:
                carb.log_error(
                    f"LLM_PDA_QA EVIDENCE_WRITE_FAILURE run_id={run_id}: {traceback.format_exc()}"
                )
                exit_code = 1
        carb.log_info(f"{END_MARKER} run_id={run_id} status={evidence['status']}")
        try:
            await _updates(app, 2)
        finally:
            app.post_quit(exit_code)


asyncio.ensure_future(_run())
