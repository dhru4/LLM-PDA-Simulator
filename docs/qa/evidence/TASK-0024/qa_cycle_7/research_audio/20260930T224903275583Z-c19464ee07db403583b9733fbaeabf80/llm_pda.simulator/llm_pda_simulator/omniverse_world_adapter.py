"""The sole F3 Omniverse/USD world-mutation adapter."""
from __future__ import annotations

import json
from pathlib import Path
import re

from pxr import Sdf, Usd, UsdGeom, UsdPhysics

from .actor_ownership import ActorOwnershipRegistry
from .world_port import (
    ActorReadModel,
    AuthorizedWorldCommand,
    CommandResult,
    PrepareKinematicCommand,
    ResolvedSceneRole,
    SceneInterfaceContract,
    SceneRole,
    SetCollisionCommand,
    SetPositionCommand,
    SetVisibilityCommand,
    VerificationReport,
)


def load_scene_interface_manifest(path: str | Path) -> SceneInterfaceContract:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if raw.get("schema") != SceneInterfaceContract.SCHEMA:
        raise ValueError("Unsupported scene-interface manifest schema.")
    roles = []
    for item in raw.get("roles", []):
        if not isinstance(item, dict):
            raise ValueError("Each scene role must be an object.")
        roles.append(SceneRole(
            str(item.get("role_id", "")),
            item.get("path"),
            bool(item.get("required", True)),
            str(item.get("actor_kind", "scene")),
        ))
    return SceneInterfaceContract(
        str(raw.get("manifest_id", "")),
        str(raw.get("root_layer", "")),
        float(raw.get("meters_per_unit", 0.0)),
        tuple(roles),
    )


class OmniverseWorldAdapter:
    """Resolves neutral actor IDs to private USD handles and verifies every write."""

    def __init__(self, stage, ownership: ActorOwnershipRegistry) -> None:
        if stage is None:
            raise RuntimeError("No USD stage is currently open.")
        self._stage = stage
        self._ownership = ownership
        self._actors = {}
        self._paths: dict[str, str] = {}
        self._verified = False

    def verify(self, contract: SceneInterfaceContract) -> VerificationReport:
        errors = []
        resolved = []
        role_ids = set()
        paths = set()
        root_identifier = str(self._stage.GetRootLayer().identifier)
        root_name = Path(root_identifier.replace("\\", "/")).name
        stage_units = float(UsdGeom.GetStageMetersPerUnit(self._stage))
        if not contract.manifest_id.strip():
            errors.append("manifest_id is missing")
        if root_name != contract.root_layer:
            errors.append(
                f"root layer mismatch: expected {contract.root_layer!r}, got {root_name!r}"
            )
        if stage_units <= 0.0:
            errors.append("stage meters-per-unit must be positive")
        elif contract.meters_per_unit <= 0.0 or abs(stage_units - contract.meters_per_unit) > 1e-12:
            errors.append(
                f"stage meters-per-unit mismatch: expected {contract.meters_per_unit}, got {stage_units}"
            )
        candidates = {}
        for role in contract.roles:
            role_id = role.role_id.strip()
            if not role_id or role_id in role_ids:
                errors.append(f"duplicate or invalid role id: {role.role_id!r}")
                continue
            role_ids.add(role_id)
            if role.actor_kind not in {
                "ego", "camera", "cabin", "collision", "traffic", "unavailable"
            }:
                errors.append(f"role {role_id!r} has invalid actor kind {role.actor_kind!r}")
                continue
            if role.path is None:
                if role.required:
                    errors.append(f"required role {role_id!r} is unavailable")
                elif role.actor_kind != "unavailable":
                    errors.append(f"unavailable role {role_id!r} must be explicitly marked unavailable")
                continue
            if role.actor_kind == "unavailable":
                errors.append(f"unavailable role {role_id!r} may not resolve to a path")
                continue
            if (
                not isinstance(role.path, str)
                or not Sdf.Path.IsValidPathString(role.path)
                or not re.fullmatch(r"/(?:[A-Za-z_][A-Za-z0-9_]*)(?:/[A-Za-z_][A-Za-z0-9_]*)*", role.path)
            ):
                errors.append(f"role {role_id!r} has an invalid path")
                continue
            path = str(role.path)
            if not path.startswith("/") or path in paths:
                errors.append(f"role {role_id!r} has a duplicate or non-absolute path")
                continue
            paths.add(path)
            prim = self._stage.GetPrimAtPath(path)
            if not prim.IsValid():
                if role.required:
                    errors.append(f"required role {role_id!r} was not found at {path}")
                continue
            candidates[role_id] = prim
            resolved.append(ResolvedSceneRole(role_id, path, role.actor_kind))
        self._verified = not errors
        if self._verified:
            self._actors = candidates
            self._paths = {item.role_id: item.path for item in resolved}
        else:
            self._actors = {}
            self._paths = {}
        return VerificationReport(
            self._verified, tuple(errors), tuple(resolved) if self._verified else (),
            stage_units, root_identifier,
        )

    @staticmethod
    def _translate_op(prim, *, create: bool = False):
        xform = UsdGeom.Xformable(prim)
        for op in xform.GetOrderedXformOps():
            if op.GetOpType() == UsdGeom.XformOp.TypeTranslate:
                return op
        if create:
            return xform.AddTranslateOp()
        raise RuntimeError("Resolved actor has no translate operation.")

    @staticmethod
    def _set_collision(prim, enabled: bool) -> None:
        found = False
        for item in Usd.PrimRange(prim):
            if item.HasAPI(UsdPhysics.CollisionAPI):
                UsdPhysics.CollisionAPI(item).CreateCollisionEnabledAttr().Set(bool(enabled))
                found = True
        if not found:
            UsdPhysics.CollisionAPI.Apply(prim).CreateCollisionEnabledAttr().Set(bool(enabled))

    def _actor(self, actor_id: str):
        if not self._verified:
            raise RuntimeError("Scene interface has not been verified.")
        prim = self._actors.get(actor_id)
        if prim is None:
            raise RuntimeError(f"Actor {actor_id!r} is not resolved in the scene interface.")
        return prim

    def read_actor(self, actor_id: str) -> ActorReadModel:
        current = self._translate_op(self._actor(actor_id)).Get()
        return ActorReadModel(
            actor_id, (float(current[0]), float(current[1]), float(current[2]))
        )

    def commit(self, commands: tuple[AuthorizedWorldCommand, ...]) -> tuple[CommandResult, ...]:
        for command in commands:
            registration = self._ownership.authorize(command.authorization)
            if registration.backend_path != self._paths.get(command.authorization.actor_id):
                raise RuntimeError("Registered backend path does not match the resolved scene role.")
        results = []
        for command in commands:
            authorization = command.authorization
            prim = self._actor(authorization.actor_id)
            mutation = command.mutation
            if isinstance(mutation, PrepareKinematicCommand):
                rigid = UsdPhysics.RigidBodyAPI.Apply(prim)
                rigid.CreateRigidBodyEnabledAttr(bool(mutation.enabled))
                rigid.CreateKinematicEnabledAttr(bool(mutation.enabled))
                self._set_collision(prim, mutation.enabled)
            elif isinstance(mutation, SetCollisionCommand):
                self._set_collision(prim, mutation.enabled)
            elif isinstance(mutation, SetVisibilityCommand):
                imageable = UsdGeom.Imageable(prim)
                imageable.MakeVisible() if mutation.visible else imageable.MakeInvisible()
            elif isinstance(mutation, SetPositionCommand):
                op = self._translate_op(prim, create=True)
                current = op.Get()
                op.Set(type(current)(*mutation.position_units))
            else:
                raise TypeError(f"Unsupported world mutation: {type(mutation).__name__}")
            self._ownership.record_apply(authorization)
            results.append(CommandResult(
                authorization.actor_id, type(mutation).__name__, True
            ))
        return tuple(results)


__all__ = ["OmniverseWorldAdapter", "load_scene_interface_manifest"]
