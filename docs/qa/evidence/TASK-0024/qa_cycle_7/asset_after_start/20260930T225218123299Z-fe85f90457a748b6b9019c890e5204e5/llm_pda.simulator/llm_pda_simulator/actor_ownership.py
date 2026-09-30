"""Pure actor registration, exclusive mutation leases, and deterministic audit."""
from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Iterable
from uuid import NAMESPACE_URL, uuid5

from .world_port import MutationAuthorization


class OwnershipError(RuntimeError):
    pass


@dataclass(frozen=True)
class ActorRegistration:
    actor_id: str
    actor_kind: str
    backend_path: str
    owner_id: str
    scopes: tuple[str, ...]
    run_id: str
    epoch: int


@dataclass(frozen=True)
class OwnershipAuditEvent:
    sequence: int
    action: str
    actor_id: str
    owner_id: str
    scope: str
    run_id: str
    epoch: int
    lease_id: str = ""
    reason: str = ""


class ActorOwnershipRegistry:
    """Registers one owner per actor and issues exclusive leases for one epoch."""

    SCHEMA: ClassVar[str] = "llm_pda_actor_ownership_v1"
    VERSION: ClassVar[int] = 1
    DEFAULT_PROHIBITED_OWNERS: ClassVar[frozenset[str]] = frozenset(
        {"perception", "ui", "hmi", "logger", "ai", "devices", "recorder"}
    )

    def __init__(
        self, run_id: str = "runtime", epoch: int = 0,
        prohibited_owners: Iterable[str] = DEFAULT_PROHIBITED_OWNERS,
    ) -> None:
        self.run_id = self._text(run_id, "run_id")
        self.epoch = int(epoch)
        if self.epoch < 0:
            raise ValueError("epoch must be non-negative.")
        self._prohibited = frozenset(str(v).strip().lower() for v in prohibited_owners)
        self._registrations: dict[str, ActorRegistration] = {}
        self._paths: dict[str, str] = {}
        self._leases: dict[tuple[str, str], MutationAuthorization] = {}
        self._acquisition_order: list[str] = []
        self._audit: list[OwnershipAuditEvent] = []

    @staticmethod
    def _text(value: str, label: str) -> str:
        result = str(value).strip()
        if not result:
            raise ValueError(f"{label} must not be empty.")
        return result

    def _record(self, action: str, actor_id: str, owner_id: str, scope: str,
                lease_id: str = "", reason: str = "") -> None:
        self._audit.append(OwnershipAuditEvent(
            len(self._audit) + 1, action, actor_id, owner_id, scope,
            self.run_id, self.epoch, lease_id, reason,
        ))

    def register(self, actor_id: str, actor_kind: str, backend_path: str,
                 owner_id: str, scopes: Iterable[str]) -> ActorRegistration:
        actor_id = self._text(actor_id, "actor_id")
        actor_kind = self._text(actor_kind, "actor_kind")
        backend_path = self._text(backend_path, "backend_path")
        owner_id = self._text(owner_id, "owner_id")
        scope_values = tuple(dict.fromkeys(self._text(v, "scope") for v in scopes))
        try:
            if owner_id.lower() in self._prohibited:
                raise OwnershipError(f"Owner {owner_id!r} is read-only and may not mutate actors.")
            if not scope_values:
                raise OwnershipError("At least one mutation scope is required.")
            if actor_id in self._registrations:
                raise OwnershipError(f"Actor {actor_id!r} is already registered.")
            overlap = next((
                existing for existing in self._paths
                if backend_path == existing
                or backend_path.startswith(existing.rstrip("/") + "/")
                or existing.startswith(backend_path.rstrip("/") + "/")
            ), None)
            if overlap is not None:
                raise OwnershipError(
                    f"Backend path {backend_path!r} overlaps actor {self._paths[overlap]!r}."
                )
        except OwnershipError as exc:
            self._record("reject", actor_id, owner_id, ",".join(scope_values), reason=str(exc))
            raise
        item = ActorRegistration(
            actor_id, actor_kind, backend_path, owner_id, scope_values, self.run_id, self.epoch
        )
        self._registrations[actor_id] = item
        self._paths[backend_path] = actor_id
        self._record("register", actor_id, owner_id, ",".join(scope_values))
        return item

    def acquire(self, actor_id: str, owner_id: str, scope: str) -> MutationAuthorization:
        actor_id = self._text(actor_id, "actor_id")
        owner_id = self._text(owner_id, "owner_id")
        scope = self._text(scope, "scope")
        try:
            registration = self._registrations.get(actor_id)
            if owner_id.lower() in self._prohibited:
                raise OwnershipError(f"Owner {owner_id!r} is read-only and may not acquire leases.")
            if registration is None:
                raise OwnershipError(f"Actor {actor_id!r} is not registered.")
            if registration.owner_id != owner_id:
                raise OwnershipError(
                    f"Actor {actor_id!r} belongs to {registration.owner_id!r}, not {owner_id!r}."
                )
            if scope not in registration.scopes:
                raise OwnershipError(f"Scope {scope!r} is not registered for actor {actor_id!r}.")
            key = (actor_id, scope)
            if key in self._leases:
                raise OwnershipError(f"Actor {actor_id!r} scope {scope!r} already has a lease.")
        except OwnershipError as exc:
            self._record("reject", actor_id, owner_id, scope, reason=str(exc))
            raise
        lease_id = str(uuid5(
            NAMESPACE_URL,
            f"llm-pda:{self.run_id}:{self.epoch}:{actor_id}:{owner_id}:{scope}",
        ))
        lease = MutationAuthorization(
            lease_id, actor_id, owner_id, scope, self.run_id, self.epoch
        )
        self._leases[(actor_id, scope)] = lease
        self._acquisition_order.append(lease_id)
        self._record("acquire", actor_id, owner_id, scope, lease_id)
        return lease

    def authorize(self, authorization: MutationAuthorization) -> ActorRegistration:
        key = (authorization.actor_id, authorization.scope)
        current = self._leases.get(key)
        try:
            if authorization.run_id != self.run_id or authorization.epoch != self.epoch:
                raise OwnershipError("Mutation lease is stale for the current run/epoch.")
            if current != authorization:
                raise OwnershipError("Mutation requires the exact active lease identity.")
            registration = self._registrations.get(authorization.actor_id)
            if registration is None or registration.owner_id != authorization.owner_id:
                raise OwnershipError("Mutation owner does not match the registered actor owner.")
        except OwnershipError as exc:
            self._record(
                "reject", authorization.actor_id, authorization.owner_id,
                authorization.scope, authorization.lease_id, str(exc),
            )
            raise
        return registration

    def record_apply(self, authorization: MutationAuthorization) -> None:
        self.authorize(authorization)
        self._record(
            "apply", authorization.actor_id, authorization.owner_id,
            authorization.scope, authorization.lease_id,
        )

    def release(self, authorization: MutationAuthorization) -> None:
        self.authorize(authorization)
        self._leases.pop((authorization.actor_id, authorization.scope))
        if authorization.lease_id in self._acquisition_order:
            self._acquisition_order.remove(authorization.lease_id)
        self._record(
            "release", authorization.actor_id, authorization.owner_id,
            authorization.scope, authorization.lease_id,
        )

    def release_all_reverse(self) -> tuple[str, ...]:
        released = []
        by_id = {lease.lease_id: lease for lease in self._leases.values()}
        for lease_id in reversed(tuple(self._acquisition_order)):
            lease = by_id.get(lease_id)
            if lease is not None:
                self.release(lease)
                released.append(lease_id)
        return tuple(released)

    def reset_epoch(self) -> int:
        self.release_all_reverse()
        self.epoch += 1
        self._record("epoch", "*", "registry", "*", reason="reset invalidated leases")
        return self.epoch

    def registrations(self) -> tuple[ActorRegistration, ...]:
        return tuple(self._registrations.values())

    def active_leases(self) -> tuple[MutationAuthorization, ...]:
        return tuple(self._leases.values())

    def audit_events(self) -> tuple[OwnershipAuditEvent, ...]:
        return tuple(self._audit)


__all__ = [
    "ActorOwnershipRegistry", "ActorRegistration", "OwnershipAuditEvent", "OwnershipError",
]
