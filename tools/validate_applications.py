#!/usr/bin/env python3
"""Offline application provenance/isolation checks; never import simulator or Kit."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
# Frozen observed hashes supplied by the approved design, not candidate metadata.
OBSERVED_RAW_SHA256 = "30c0bff301d86ac888cc540a9ed7508334f089330632591666517994a5409da0"
BASE_BYTE_SHA256 = "b499ff67a4ae7be3a69f1c3b633f88df196d2977e111002b615c92da797784e9"
BASE_EFFECTIVE_SHA256 = "6c91532c1b9380d39ca90f5e632435807b99041dda6b0a4982714a7a4bf20c9a"
XR_DEPENDENCIES = {
    "llmpda.sim": {"version": "=0.1.0"},
    "omni.kit.xr.core": {},
    "omni.kit.xr.cloudxr": {},
}


def effective_hash(config: dict) -> str:
    canonical = json.dumps(config, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def validate_applications(repo_root: Path = ROOT) -> dict:
    apps = Path(repo_root) / "apps"
    base_bytes = (apps / "llmpda.sim.kit").read_bytes()
    base = tomllib.loads(base_bytes.decode("utf-8"))
    xr = tomllib.loads((apps / "llmpda.sim.xr.kit").read_text(encoding="utf-8"))
    provenance = json.loads((apps / "application_provenance.json").read_text(encoding="utf-8"))
    if hashlib.sha256(base_bytes).hexdigest() != BASE_BYTE_SHA256:
        raise ValueError("Base app bytes differ from the approved normalized source (including notices).")
    if effective_hash(base) != BASE_EFFECTIVE_SHA256:
        raise ValueError("Base effective configuration differs from the observed baseline.")
    required_provenance = {
        "schema": "llm_pda_application_provenance_v1",
        "source_and_built_byte_sha256": OBSERVED_RAW_SHA256,
        "repository_base_byte_sha256": BASE_BYTE_SHA256,
        "effective_toml_sha256": BASE_EFFECTIVE_SHA256,
        "application_version": "0.1.0",
        "kit_sdk_version": "110.2.0+feature.342835.698af100.gl",
        "dependency_count": 50, "enabled_lock_count": 26,
    }
    for key, value in required_provenance.items():
        if provenance.get(key) != value:
            raise ValueError(f"Provenance mismatch: {key}")
    if len(base["dependencies"]) != 50 or len(base["settings"]["app"]["exts"]["enabled"]) != 26:
        raise ValueError("Observed dependency/lock counts changed.")
    if any(name.startswith("omni.kit.xr") for name in base["dependencies"]):
        raise ValueError("Desktop app has an XR dependency.")
    if set(xr) != {"package", "dependencies", "settings"}:
        raise ValueError("XR app has unexpected configuration sections.")
    if xr["dependencies"] != XR_DEPENDENCIES:
        raise ValueError("XR must inherit exact base 0.1.0 and only the approved minimal core/CloudXR dependencies.")
    if xr["package"] != {
        "title": "LLM-PDA Simulator XR", "version": "0.1.0",
        "description": "XR application layer over the observed desktop simulator app.",
        "keywords": ["app"],
    }:
        raise ValueError("XR package metadata differs from the approved source foundation.")
    expected_settings = {"app": {
        "window": {"title": "LLM-PDA Simulator XR"},
        "environment": {"name": base["settings"]["app"]["environment"]["name"]},
    }}
    if xr["settings"] != expected_settings:
        raise ValueError("XR settings may only set the approved title and echo the base environment name; no science or auto-start settings.")
    extension = Path(repo_root) / "extension" / "llm_pda.simulator"
    config = tomllib.loads((extension / "config" / "extension.toml").read_text(encoding="utf-8"))
    if any(name.startswith("omni.kit.xr") for name in config.get("dependencies", {})):
        raise ValueError("Simulator core config must remain independent of XR.")
    for path in sorted((extension / "llm_pda_simulator").glob("*.py")):
        if "omni.kit.xr" in path.read_text(encoding="utf-8"):
            raise ValueError(f"XR reference in simulator core: {path.name}")
    return {"status": "PASS_OFFLINE", "base_effective_sha256": BASE_EFFECTIVE_SHA256,
            "dependency_count": 50, "enabled_lock_count": 26,
            "xr_runtime": "UNVERIFIED: static validation does not resolve vendor packages or defaults"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(validate_applications(args.repo_root), indent=2))
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print(f"Application validation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
