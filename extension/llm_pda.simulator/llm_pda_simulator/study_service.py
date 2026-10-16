"""Application facade for pure study resolution and current runtime compatibility."""
from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, ClassVar, Optional

from .platform_contracts import (
    ConditionDefinition,
    LabProfile,
    LabProfileV2,
    ResolvedTrialPlan,
    ResolvedTrialPlanV3,
    ScenarioDefinition,
    SceneInterfaceManifest,
    StudyDefinition,
    resolve_trial_plan,
    resolve_trial_plan_v3,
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

    @staticmethod
    def open_xr_command_audit(*, schema=None):
        """Public logging factory; needs no runtime, manager or participant context."""
        from .experiment_logger import ExperimentLogger
        return (ExperimentLogger.open_xr_command_audit() if schema is None else
                ExperimentLogger.open_xr_command_audit(schema=schema))

    SCHEMA: ClassVar[str] = "llm_pda_study_service_v1"
    VERSION: ClassVar[int] = 1

    def __init__(self, runtime: Optional[PlatformRuntime] = None) -> None:
        self._runtime = runtime or PlatformRuntime()
        self._definitions: Optional[
            tuple[
                StudyDefinition,
                ScenarioDefinition,
                ConditionDefinition,
                LabProfile | LabProfileV2,
                SceneInterfaceManifest,
            ]
        ] = None
        self._resolved_plan: Optional[ResolvedTrialPlan | ResolvedTrialPlanV3] = None
        self._armed_plan: Optional[ResolvedTrialPlan | ResolvedTrialPlanV3] = None
        self._device_mappings = {}

    @classmethod
    def for_stage(cls, stage: Any, *, manager_factory: Any = None) -> "StudyService":
        return cls(PlatformRuntime.for_stage(stage, manager_factory=manager_factory))

    def load(
        self,
        study: StudyDefinition,
        scenario: ScenarioDefinition,
        condition: ConditionDefinition,
        lab_profile: LabProfile | LabProfileV2,
        scene_manifest: SceneInterfaceManifest,
    ) -> None:
        expected = (
            (study, StudyDefinition, "study"),
            (scenario, ScenarioDefinition, "scenario"),
            (condition, ConditionDefinition, "condition"),
            (scene_manifest, SceneInterfaceManifest, "scene_manifest"),
        )
        for value, expected_type, name in expected:
            if not isinstance(value, expected_type):
                raise TypeError(f"{name} must be a {expected_type.__name__}.")
        if not isinstance(lab_profile, (LabProfile, LabProfileV2)):
            raise TypeError("lab_profile must be a LabProfile or LabProfileV2.")
        self._runtime.load()
        self._definitions = (study, scenario, condition, lab_profile, scene_manifest)
        self._resolved_plan = None
        self._armed_plan = None
        self._device_mappings = {}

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
            if isinstance(lab_profile, LabProfileV2):
                resolved_devices = lab_profile.resolve_bindings()
                missing_declared = sorted(set(study.required_capabilities).difference(resolved_devices))
                if missing_declared:
                    raise ValueError("Required capability resolution failed (missing: " + ", ".join(missing_declared) + ").")
                capabilities = {
                    key: (value.binding_id if value is not None else "optional.absent")
                    for key, value in resolved_devices.items()
                }
            else:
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

    def resolve(self, *, seed: int, plan_id: str) -> ResolvedTrialPlan | ResolvedTrialPlanV3:
        mode = self._runtime.status().runtime_mode
        if mode is None:
            raise RuntimeError("Select an explicit runtime mode before resolution.")
        study, scenario, condition, lab_profile, scene_manifest = self._require_definitions()
        legacy_profile = lab_profile
        if isinstance(lab_profile, LabProfileV2):
            device_resolution = lab_profile.resolve_bindings()
            legacy_profile = LabProfile(
                lab_profile.profile_id,
                {
                    key: value.binding_id
                    for key, value in device_resolution.items()
                    if value is not None
                },
            )
        base_plan = resolve_trial_plan(
            study, scenario, condition, legacy_profile, scene_manifest,
            seed=seed,
            plan_id=plan_id,
            runtime_mode=mode,
        )
        plan = (
            resolve_trial_plan_v3(
                base_plan,
                lab_profile,
                device_seed=seed,
                clock_mappings=self._device_mappings,
            )
            if isinstance(lab_profile, LabProfileV2)
            else base_plan
        )
        self._runtime.resolve(plan.content_digest, plan.runtime_mode)
        self._resolved_plan = plan
        return plan

    def select_runtime_mode(self, runtime_mode: RuntimeMode | str) -> RuntimeMode:
        return self._runtime.select_runtime_mode(runtime_mode)

    def arm(self, plan_digest: str) -> ResolvedTrialPlan | ResolvedTrialPlanV3:
        if self._resolved_plan is None:
            raise RuntimeError("Resolve a trial plan before arming.")
        legacy_snapshots = self._resolved_plan.to_dict()
        self._runtime.arm(
            plan_digest,
            runtime_mode=self._resolved_plan.runtime_mode,
            raw_scenario=legacy_snapshots["scenario"],
            raw_condition=legacy_snapshots["condition"],
            device_plan=(
                {
                    key: legacy_snapshots[key]
                    for key in (
                        "lab_profile_v2", "resolved_device_bindings",
                        "device_seed", "device_profile_digest", "clock_mappings",
                    )
                }
                if isinstance(self._resolved_plan, ResolvedTrialPlanV3)
                else None
            ),
        )
        self._armed_plan = self._resolved_plan
        return self._armed_plan

    @property
    def armed_plan(self) -> Optional[ResolvedTrialPlan | ResolvedTrialPlanV3]:
        return self._armed_plan

    def start(self, experiment_context: Optional[dict[str, Any]] = None) -> Any:
        return self._runtime.start(experiment_context)

    def configure_devices(self, adapters, *, mappings=None, host_clock=None) -> None:
        _, _, _, profile, _ = self._require_definitions()
        if not isinstance(profile, LabProfileV2):
            raise RuntimeError("Device configuration requires LabProfile v2.")
        resolved = profile.resolve_bindings()
        bindings = tuple(value for value in resolved.values() if value is not None)
        self._runtime.configure_devices(
            bindings, adapters, mappings=mappings, host_clock=host_clock
        )
        self._device_mappings = dict(mappings or {})

    def pause(self) -> None:
        return self._runtime.pause()

    def reset(self) -> Any:
        result, _ = self._runtime.reset()
        return result

    def abort(self) -> Any:
        return self._runtime.abort()

    def finalize(self, **kwargs: Any) -> Any:
        return self._runtime.finalize(**kwargs)

    def configured_output_location(self):
        """Existing logger output root; does not reconfigure logging."""
        from .paths import EXPERIMENT_DIR
        return EXPERIMENT_DIR

    def configure_external_llm(self, provider_config, **injected_dependencies):
        """Inject operator configuration into the live owner; never from study JSON."""
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            raise RuntimeError("A live runtime is required for external LLM configuration.")
        configure = getattr(manager, "configure_external_llm", None)
        if not callable(configure):
            raise RuntimeError("Live runtime does not support external LLM configuration.")
        return configure(provider_config, **injected_dependencies)

    def external_llm_descriptors(self):
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            from .external_llm_sources import default_registry
            return default_registry().descriptors()
        describe = getattr(manager, "external_llm_descriptors", None)
        if not callable(describe):
            raise RuntimeError("Live runtime does not expose external LLM data sources.")
        return describe()

    def disable_external_llm(self):
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            raise RuntimeError("A live runtime is required for external LLM configuration.")
        disable = getattr(manager, "disable_external_llm", None)
        if not callable(disable):
            raise RuntimeError("Live runtime does not support external LLM disablement.")
        return disable()

    def external_llm_readiness(self):
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            return {"status": "not_configured"}
        readiness = getattr(manager, "external_llm_readiness", None)
        if not callable(readiness):
            return {"status": "failed", "reason": "provider_unavailable"}
        return readiness()

    def external_llm_monitor(self):
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            return {
                "enabled": False, "readiness": {"status": "not_configured"},
                "last_request": None, "last_result": None,
            }
        monitor = getattr(manager, "external_llm_monitor", None)
        if not callable(monitor):
            return {
                "enabled": False, "readiness": {"status": "unavailable"},
                "last_request": None, "last_result": None,
            }
        return copy.deepcopy(monitor())

    def observe_readiness(self, definitions=None) -> dict[str, dict[str, Any]]:
        """Read-only observations; definition preflight does not imply live readiness."""
        manager = self._runtime._manager
        unavailable = {"status": "unavailable"}
        result = {name: dict(unavailable) for name in ("backend", "scene", "provider", "devices")}
        if manager is None or self.status().closed:
            return result
        result["backend"] = {"status": "ready" if getattr(manager, "_subscription", None) is not None else "unavailable"}
        verification = getattr(manager, "scene_verification", None)
        adapter = getattr(manager, "world_adapter", None)
        if adapter is not None:
            try:
                verification = adapter.verify(manager.scene_interface)
            except (AttributeError, RuntimeError, ValueError):
                verification = None
        if verification is not None:
            result["scene"] = {"status": "ready" if verification.ok else "failed"}
        # Recheck selected plan role paths in the actual live stage.
        selected = definitions if definitions is not None else self._definitions
        if selected is not None:
            study, _, condition, profile, manifest = selected
            stage = getattr(manager, "stage", None)
            if stage is not None:
                try:
                    missing = [path for path in manifest.role_paths.values()
                               if path is not None and not stage.GetPrimAtPath(path).IsValid()]
                    if missing:
                        result["scene"] = {"status": "failed", "missing": missing}
                except (AttributeError, RuntimeError):
                    result["scene"] = dict(unavailable)
            condition_manager = getattr(manager, "condition_manager", None)
            providers = getattr(condition_manager, "available_provider_ids", None)
            if providers is not None:
                provider_id = condition.to_dict().get("decision", {}).get("provider_id", "fixed")
                readiness = getattr(condition_manager, "provider_readiness", None)
                if provider_id not in providers:
                    result["provider"] = {"status": "failed", "reason": "provider_unavailable"}
                elif callable(readiness):
                    result["provider"] = dict(readiness(provider_id))
                else:
                    result["provider"] = {"status": "ready" if provider_id == "fixed" else "failed"}
            # Existing device configuration/health has no generic run-ready observation.
            # Required devices remain unavailable here rather than guessed healthy.
            has_devices = bool(study.required_capabilities)
            if isinstance(profile, LabProfileV2):
                has_devices = has_devices or any(x.required for x in profile.requirements)
            result["devices"] = {"status": "unavailable" if has_devices else "ready"}
        return result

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
        warning_execution_mode: str = "PREPARED",
    ) -> Any:
        if warning_execution_mode == "PREPARED":
            return self._runtime.compatibility_prepare(
                raw_scenario, raw_condition, runtime_mode=runtime_mode
            )
        return self._runtime.compatibility_prepare(
            raw_scenario, raw_condition, runtime_mode=runtime_mode,
            warning_execution_mode=warning_execution_mode
        )

    def run(self, experiment_context: Optional[dict[str, Any]] = None) -> Any:
        return self._runtime.compatibility_start(experiment_context)

    def prepare_warning(self, experiment_context: Optional[dict[str, Any]] = None) -> Any:
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            raise RuntimeError("A live runtime is required for warning preparation.")
        return manager.prepare_warning(experiment_context)

    def preparation_status(self) -> dict[str, Any]:
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            return {"status": "NOT_PREPARED", "reason": "runtime_unavailable"}
        return manager.preparation_status()

    def prepared_warning(self) -> Any:
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            return None
        return manager.prepared_warning()

    def set_warning_execution_mode(self, mode: str) -> str:
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            raise RuntimeError("A live runtime is required to select warning execution mode.")
        return manager.set_warning_execution_mode(mode)

    @property
    def warning_execution_mode(self) -> str:
        manager = self._runtime._manager
        return manager.warning_execution_mode if manager is not None else "PREPARED"

    def request_warning_traffic_update(self) -> dict[str, Any]:
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            raise RuntimeError("A live runtime is required for warning update.")
        return manager.request_warning_traffic_update()

    def warning_preparation_sources(self) -> dict[str, Any]:
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            return {"scenario": None, "condition": None, "provider_policy_digest": None}
        from copy import deepcopy
        return {
            "scenario": deepcopy(manager.active_scenario),
            "condition": deepcopy(manager.condition_manager.active_condition),
            "provider_policy_digest": manager.provider_policy_digest(),
        }

    def load_personalization_context(self, raw_context: Any) -> str:
        """Assign an approved category mapping to the prepared, idle trial."""
        return self._runtime.compatibility_load_personalization_context(raw_context)

    def load_research_selection_binding(self, raw_binding: Any) -> dict[str, str]:
        """Bind one approved catalog to the currently prepared, idle live trial."""
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            raise RuntimeError("A live runtime is required for research selection.")
        bind = getattr(manager, "load_research_selection_binding", None)
        if not callable(bind):
            raise RuntimeError("Live runtime does not support research selection.")
        return bind(raw_binding)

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

    def visual_presentation(self) -> dict[str, Any] | None:
        """Read current executed visual output from this service's existing HMI."""
        manager = self._runtime._manager
        if manager is None or self.status().closed:
            return None
        return manager.hmi.visual_presentation()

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
