"""Application facade for pure study resolution and current runtime compatibility."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar, Optional

from .platform_contracts import (
    ConditionDefinition,
    LabProfile,
    ResolvedTrialPlan,
    ScenarioDefinition,
    SceneInterfaceManifest,
    StudyDefinition,
    resolve_trial_plan,
)
from .platform_runtime import PlatformRuntime, RuntimeEvent, RuntimeStatus
from .runtime_mode import RuntimeMode


@dataclass(frozen=True)
class ValidationReport:
    errors: tuple[str, ...]
    warnings: tuple[str, ...] = ()

    SCHEMA: ClassVar[str] = "llm_pda_study_validation_report_v1"
    VERSION: ClassVar[int] = 1

    @property
    def ok(self) -> bool:
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "ok": self.ok,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
        }


@dataclass(frozen=True)
class PreflightReport:
    errors: tuple[str, ...]
    resolved_capabilities: tuple[tuple[str, str], ...] = ()
    resolved_scene_roles: tuple[tuple[str, str], ...] = ()

    SCHEMA: ClassVar[str] = "llm_pda_preflight_report_v1"
    VERSION: ClassVar[int] = 1

    @property
    def ok(self) -> bool:
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "ok": self.ok,
            "errors": list(self.errors),
            "resolved_capabilities": dict(self.resolved_capabilities),
            "resolved_scene_roles": dict(self.resolved_scene_roles),
        }


class StudyService:
    """Authoritative F2 control facade without GUI or Kit types in its API."""

    SCHEMA: ClassVar[str] = "llm_pda_study_service_v1"
    VERSION: ClassVar[int] = 1

    def __init__(self, runtime: Optional[PlatformRuntime] = None) -> None:
        self._runtime = runtime or PlatformRuntime()
        self._definitions: Optional[
            tuple[
                StudyDefinition,
                ScenarioDefinition,
                ConditionDefinition,
                LabProfile,
                SceneInterfaceManifest,
            ]
        ] = None
        self._resolved_plan: Optional[ResolvedTrialPlan] = None
        self._armed_plan: Optional[ResolvedTrialPlan] = None

    @classmethod
    def for_stage(cls, stage: Any, *, manager_factory: Any = None) -> "StudyService":
        return cls(PlatformRuntime.for_stage(stage, manager_factory=manager_factory))

    def load(
        self,
        study: StudyDefinition,
        scenario: ScenarioDefinition,
        condition: ConditionDefinition,
        lab_profile: LabProfile,
        scene_manifest: SceneInterfaceManifest,
    ) -> None:
        expected = (
            (study, StudyDefinition, "study"),
            (scenario, ScenarioDefinition, "scenario"),
            (condition, ConditionDefinition, "condition"),
            (lab_profile, LabProfile, "lab_profile"),
            (scene_manifest, SceneInterfaceManifest, "scene_manifest"),
        )
        for value, expected_type, name in expected:
            if not isinstance(value, expected_type):
                raise TypeError(f"{name} must be a {expected_type.__name__}.")
        self._runtime.load()
        self._definitions = (study, scenario, condition, lab_profile, scene_manifest)
        self._resolved_plan = None
        self._armed_plan = None

    def _require_definitions(self):
        if self._definitions is None:
            raise RuntimeError("Load exact study definitions first.")
        return self._definitions

    def validate(self) -> ValidationReport:
        study, scenario, condition, _, _ = self._require_definitions()
        errors = []
        if scenario.scenario_id not in study.scenario_ids:
            errors.append(
                f"Scenario {scenario.scenario_id!r} is not referenced by study {study.study_id!r}."
            )
        if condition.condition_id not in study.condition_ids:
            errors.append(
                f"Condition {condition.condition_id!r} is not referenced by study {study.study_id!r}."
            )
        report = ValidationReport(tuple(errors))
        if report.ok:
            self._runtime.validate()
        return report

    def preflight(self) -> PreflightReport:
        study, _, _, lab_profile, scene_manifest = self._require_definitions()
        errors = []
        capabilities = {}
        roles = {}
        try:
            capabilities = dict(lab_profile.resolve_required(study.required_capabilities))
        except ValueError as exc:
            errors.append(str(exc))
        try:
            roles = dict(scene_manifest.resolve_required(study.required_scene_roles))
        except ValueError as exc:
            errors.append(str(exc))
        report = PreflightReport(
            tuple(errors), tuple(sorted(capabilities.items())), tuple(sorted(roles.items()))
        )
        if report.ok:
            self._runtime.preflight()
        return report

    def resolve(self, *, seed: int, plan_id: str) -> ResolvedTrialPlan:
        mode = self._runtime.status().runtime_mode
        if mode is None:
            raise RuntimeError("Select an explicit runtime mode before resolution.")
        plan = resolve_trial_plan(
            *self._require_definitions(),
            seed=seed,
            plan_id=plan_id,
            runtime_mode=mode,
        )
        self._runtime.resolve(plan.content_digest, plan.runtime_mode)
        self._resolved_plan = plan
        return plan

    def select_runtime_mode(self, runtime_mode: RuntimeMode | str) -> RuntimeMode:
        return self._runtime.select_runtime_mode(runtime_mode)

    def arm(self, plan_digest: str) -> ResolvedTrialPlan:
        if self._resolved_plan is None:
            raise RuntimeError("Resolve a trial plan before arming.")
        legacy_snapshots = self._resolved_plan.to_dict()
        self._runtime.arm(
            plan_digest,
            runtime_mode=self._resolved_plan.runtime_mode,
            raw_scenario=legacy_snapshots["scenario"],
            raw_condition=legacy_snapshots["condition"],
        )
        self._armed_plan = self._resolved_plan
        return self._armed_plan

    @property
    def armed_plan(self) -> Optional[ResolvedTrialPlan]:
        return self._armed_plan

    def start(self, experiment_context: Optional[dict[str, Any]] = None) -> Any:
        return self._runtime.start(experiment_context)

    def pause(self) -> None:
        return self._runtime.pause()

    def reset(self) -> Any:
        result, _ = self._runtime.reset()
        return result

    def abort(self) -> Any:
        return self._runtime.abort()

    def finalize(self, **kwargs: Any) -> Any:
        return self._runtime.finalize(**kwargs)

    def status(self) -> RuntimeStatus:
        return self._runtime.status()

    def events(self) -> tuple[RuntimeEvent, ...]:
        return self._runtime.events()

    # Explicit current-GUI compatibility surface. No unrestricted attribute proxy.
    def prepare_trial(
        self,
        raw_scenario: Any,
        raw_condition: Any = None,
        *,
        runtime_mode: RuntimeMode | str = RuntimeMode.PARTICIPANT,
    ) -> Any:
        return self._runtime.compatibility_prepare(
            raw_scenario, raw_condition, runtime_mode=runtime_mode
        )

    def run(self, experiment_context: Optional[dict[str, Any]] = None) -> Any:
        return self._runtime.compatibility_start(experiment_context)

    def reset_trial(self) -> Any:
        return self._runtime.compatibility_reset()

    def abort_trial(self) -> Any:
        return self._runtime.compatibility_abort()

    def complete_trial(self, **kwargs: Any) -> Any:
        return self._runtime.compatibility_finalize(**kwargs)

    def validate_condition(self, raw_condition: Any) -> Any:
        return self._runtime.compatibility_validate_condition(raw_condition)

    def preview_condition(self, raw_condition: Any) -> Any:
        return self._runtime.compatibility_preview_condition(raw_condition)

    def clear_hmi(self) -> Any:
        return self._runtime.compatibility_clear_hmi()

    def trial_status(self) -> Any:
        return self._runtime.compatibility_trial_status()

    @property
    def is_applied(self) -> bool:
        return self._runtime.compatibility_is_applied()

    @property
    def active_scenario(self) -> Any:
        return self._runtime.compatibility_active_scenario()

    def invalidate_prepared_trial(self) -> None:
        self._runtime.compatibility_invalidate_prepared_trial()

    def shutdown(self) -> None:
        self._runtime.shutdown()


__all__ = ["PreflightReport", "RuntimeMode", "StudyService", "ValidationReport"]
