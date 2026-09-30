"""Pure, backend-neutral contracts for verified world access and mutation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Protocol, runtime_checkable


@dataclass(frozen=True)
class SceneRole:
    role_id: str
    path: str | None
    required: bool = True
    actor_kind: str = "scene"


@dataclass(frozen=True)
class SceneInterfaceContract:
    manifest_id: str
    root_layer: str
    meters_per_unit: float
    roles: tuple[SceneRole, ...]

    SCHEMA: ClassVar[str] = "llm_pda_scene_interface_manifest_v1"
    VERSION: ClassVar[int] = 1


@dataclass(frozen=True)
class ResolvedSceneRole:
    role_id: str
    path: str
    actor_kind: str


@dataclass(frozen=True)
class VerificationReport:
    ok: bool
    errors: tuple[str, ...]
    roles: tuple[ResolvedSceneRole, ...]
    meters_per_unit: float | None
    root_layer: str | None


@dataclass(frozen=True)
class ActorReadModel:
    actor_id: str
    position_units: tuple[float, float, float]


@dataclass(frozen=True)
class MutationAuthorization:
    lease_id: str
    actor_id: str
    owner_id: str
    scope: str
    run_id: str
    epoch: int


@dataclass(frozen=True)
class PrepareKinematicCommand:
    enabled: bool = True


@dataclass(frozen=True)
class SetCollisionCommand:
    enabled: bool


@dataclass(frozen=True)
class SetVisibilityCommand:
    visible: bool


@dataclass(frozen=True)
class SetPositionCommand:
    position_units: tuple[float, float, float]


WorldMutation = (
    PrepareKinematicCommand | SetCollisionCommand | SetVisibilityCommand | SetPositionCommand
)


@dataclass(frozen=True)
class AuthorizedWorldCommand:
    authorization: MutationAuthorization
    mutation: WorldMutation


@dataclass(frozen=True)
class CommandResult:
    actor_id: str
    mutation_type: str
    applied: bool


@runtime_checkable
class WorldPort(Protocol):
    """The only public world boundary; signatures contain no backend types."""

    def verify(self, contract: SceneInterfaceContract) -> VerificationReport: ...

    def read_actor(self, actor_id: str) -> ActorReadModel: ...

    def commit(
        self, commands: tuple[AuthorizedWorldCommand, ...]
    ) -> tuple[CommandResult, ...]: ...


__all__ = [
    "ActorReadModel", "AuthorizedWorldCommand", "CommandResult",
    "MutationAuthorization", "PrepareKinematicCommand", "ResolvedSceneRole",
    "SceneInterfaceContract", "SceneRole", "SetCollisionCommand",
    "SetPositionCommand", "SetVisibilityCommand", "VerificationReport", "WorldPort",
]
