#!/usr/bin/env python3
"""Deterministic offline CLI for F1 study validation and resolution."""
from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path
import sys
import types
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "extension" / "llm_pda.simulator" / "llm_pda_simulator"


def _load_pure_modules():
    if "llm_pda_simulator" not in sys.modules:
        package = types.ModuleType("llm_pda_simulator")
        package.__path__ = [str(MODULE_DIR)]
        sys.modules["llm_pda_simulator"] = package
    contracts = importlib.import_module("llm_pda_simulator.platform_contracts")
    service_module = importlib.import_module("llm_pda_simulator.study_service")
    return contracts, service_module


def _read_json(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"JSON source must contain an object: {path}")
    return value


def _add_sources(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--study", required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--condition", required=True)
    parser.add_argument("--lab-profile", required=True)
    parser.add_argument("--scene-manifest", required=True)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "preflight", "resolve"):
        command = commands.add_parser(name)
        _add_sources(command)
        if name == "resolve":
            command.add_argument("--seed", required=True, type=int)
            command.add_argument("--plan-id", required=True)
            command.add_argument(
                "--runtime-mode",
                required=True,
                choices=("AUTHORING", "PARTICIPANT", "VALIDATION", "REPLAY"),
            )
    commands.add_parser("status")
    return parser


def _service_from_sources(args: argparse.Namespace):
    contracts, service_module = _load_pure_modules()
    service = service_module.StudyService()
    service.load(
        contracts.StudyDefinition.from_mapping(_read_json(args.study)),
        contracts.ScenarioDefinition.from_mapping(_read_json(args.scenario)),
        contracts.ConditionDefinition.from_mapping(_read_json(args.condition)),
        contracts.LabProfile.from_mapping(_read_json(args.lab_profile)),
        contracts.SceneInterfaceManifest.from_mapping(_read_json(args.scene_manifest)),
    )
    return service


def _emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False))


def main(argv: Any = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "status":
            _, service_module = _load_pure_modules()
            service = service_module.StudyService()
            result: dict[str, Any] = {"status": service.status().to_dict()}
        else:
            service = _service_from_sources(args)
            validation = service.validate()
            result = {"validation": validation.to_dict()}
            if not validation.ok:
                raise ValueError("; ".join(validation.errors))
            if args.command in ("preflight", "resolve"):
                preflight = service.preflight()
                result["preflight"] = preflight.to_dict()
                if not preflight.ok:
                    raise ValueError("; ".join(preflight.errors))
            if args.command == "resolve":
                service.select_runtime_mode(args.runtime_mode)
                plan = service.resolve(seed=args.seed, plan_id=args.plan_id)
                result["plan"] = plan.to_dict()
                result["plan_digest"] = plan.content_digest
            result["status"] = service.status().to_dict()
        _emit(
            {
                "schema": "llm_pda_study_control_result_v1",
                "command": args.command,
                "ok": True,
                **result,
            }
        )
        return 0
    except Exception as exc:
        _emit(
            {
                "schema": "llm_pda_study_control_result_v1",
                "command": args.command,
                "ok": False,
                "error": str(exc),
            }
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
