from __future__ import annotations

import importlib
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "extension" / "llm_pda.simulator" / "llm_pda_simulator"


def import_pure(name: str):
    if "llm_pda_simulator" not in sys.modules:
        pkg = types.ModuleType("llm_pda_simulator")
        pkg.__path__ = [str(MODULE_DIR)]
        sys.modules["llm_pda_simulator"] = pkg
    return importlib.import_module(f"llm_pda_simulator.{name}")
