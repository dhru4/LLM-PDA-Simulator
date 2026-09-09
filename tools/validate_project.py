#!/usr/bin/env python3
"""Offline validation that does not require Omniverse to be installed."""
from __future__ import annotations

import importlib.util
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "extension" / "llm_pda.simulator"
MODULE_DIR = EXT / "llm_pda_simulator"


def load_file_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    with (EXT / "config" / "extension.toml").open("rb") as f:
        ext_version = str(tomllib.load(f)["package"]["version"])
    if version != ext_version:
        raise SystemExit(f"Version mismatch: VERSION={version}; extension.toml={ext_version}")

    # Syntax compile in memory without importing Omniverse runtime modules or
    # writing __pycache__ into the extension source tree.
    py_files = sorted(MODULE_DIR.glob("*.py"))
    for path in py_files:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")

    scenario_model = load_file_module("scenario_model_offline", MODULE_DIR / "scenario_model.py")
    condition_model = load_file_module("condition_model_offline", MODULE_DIR / "condition_model.py")

    scenario_count = 0
    for path in sorted((ROOT / "scenarios").glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        normalized = scenario_model.normalize_scenario(raw)
        if normalized.get("schema") != "llm_pda_scenario_v2":
            raise SystemExit(f"Unexpected scenario schema after normalization: {path}")
        scenario_count += 1

    condition_count = 0
    for path in sorted((ROOT / "conditions").glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        errors, warnings, normalized = condition_model.validate_condition(raw, {"fixed"})
        if errors:
            raise SystemExit(f"Condition validation failed for {path.name}: {errors}")
        condition_count += 1

    print(f"OK: v{version}; {len(py_files)} Python modules compiled; "
          f"{scenario_count} scenarios; {condition_count} conditions.")


if __name__ == "__main__":
    main()
