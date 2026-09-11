"""Pure, explicit runtime-mode contract for resolved simulator runs."""
from __future__ import annotations

from enum import Enum
from typing import Any


RUNTIME_MODE_SCHEMA = "llm_pda_runtime_mode_v1"
RUNTIME_MODE_VERSION = 1


class RuntimeMode(str, Enum):
    """The complete, frozen set of approved simulator run intents."""

    AUTHORING = "AUTHORING"
    PARTICIPANT = "PARTICIPANT"
    VALIDATION = "VALIDATION"
    REPLAY = "REPLAY"

    @classmethod
    def parse(cls, value: Any) -> "RuntimeMode":
        if isinstance(value, cls):
            return value
        if not isinstance(value, str):
            raise ValueError("runtime_mode must be one of: " + ", ".join(cls.__members__))
        try:
            return cls(value.strip().upper())
        except ValueError as exc:
            raise ValueError(
                "runtime_mode must be one of: " + ", ".join(cls.__members__)
            ) from exc

    def __str__(self) -> str:
        return self.value


__all__ = ["RUNTIME_MODE_SCHEMA", "RUNTIME_MODE_VERSION", "RuntimeMode"]
