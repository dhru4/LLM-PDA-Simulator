#!/usr/bin/env python3
"""Validate stable runtime prims in the saved scene.

Uses pxr.Usd when available (e.g. inside Kit). On ordinary CI Python, falls back to
checking required USDA declarations. The fallback catches accidental deletions/renames;
the Kit/runtime acceptance test remains authoritative for full USD composition.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

REQUIRED_PATHS = [
    "/World/WizardVehicle1/Vehicle",
    "/World/WizardVehicle1/Vehicle/DriverCamera",
    "/World/WizardVehicle1/Vehicle/SimulatorCabin",
    "/World/WizardVehicle1/Vehicle/ChassisCollision",
    "/World/DrivingDemo/CenterFrontVehicle",
    "/World/DrivingDemo/CenterRearVehicle",
    "/World/DrivingDemo/LeftFrontVehicle",
    "/World/DrivingDemo/LeftRearVehicle",
    "/World/DrivingDemo/RightFrontVehicle",
    "/World/DrivingDemo/RightRearVehicle",
]

# Expected leaf declarations for ASCII fallback.
REQUIRED_DECLARATIONS = {
    "WizardVehicle1", "Vehicle", "DriverCamera", "SimulatorCabin", "ChassisCollision",
    "DrivingDemo", "CenterFrontVehicle", "CenterRearVehicle", "LeftFrontVehicle", "LeftRearVehicle",
    "RightFrontVehicle", "RightRearVehicle",
}


def validate_with_pxr(path: Path):
    from pxr import Usd  # type: ignore
    stage = Usd.Stage.Open(str(path))
    if stage is None:
        raise SystemExit(f"Could not open USD stage: {path}")
    missing = [p for p in REQUIRED_PATHS if not stage.GetPrimAtPath(p).IsValid()]
    if missing:
        raise SystemExit("Missing required prim paths:\n" + "\n".join(missing))
    print(f"OK (pxr): {len(REQUIRED_PATHS)} required prim paths found in {path.name}")


def validate_ascii_fallback(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    declared = set(re.findall(r'\b(?:def|over|class)\s+(?:\w+\s+)?"([^"]+)"', text))
    missing = sorted(REQUIRED_DECLARATIONS - declared)
    if missing:
        raise SystemExit("USDA fallback validation missing declarations: " + ", ".join(missing))
    # The exact ego/camera paths are also referenced explicitly in the saved USDA.
    exact_refs = [
        "/World/WizardVehicle1/Vehicle/DriverCamera",
        "/World/WizardVehicle1/Vehicle/ChassisCollision",
    ]
    missing_refs = [p for p in exact_refs if p not in text]
    if missing_refs:
        raise SystemExit("USDA fallback validation missing path references: " + ", ".join(missing_refs))
    print(f"OK (USDA text fallback): required interface declarations found in {path.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("usd", type=Path)
    args = parser.parse_args()
    if not args.usd.exists():
        raise SystemExit(f"USD file not found: {args.usd}")
    try:
        import pxr  # noqa: F401
    except Exception:
        validate_ascii_fallback(args.usd)
    else:
        validate_with_pxr(args.usd)


if __name__ == "__main__":
    main()
