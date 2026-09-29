import copy

from .condition_model import (
    DEFAULT_CONDITION,
    normalize_condition,
    validate_condition,
)
from .warning_decision import WarningDecisionManager


class ConditionManager:
    """Active experimental-condition and warning-decision layer."""

    def __init__(self):
        self.decision_manager = WarningDecisionManager()
        self.active_condition = normalize_condition(DEFAULT_CONDITION)
        self.last_warning_plan = None

    @property
    def available_provider_ids(self):
        return self.decision_manager.available_provider_ids

    def register_provider(self, provider_id, provider):
        self.decision_manager.register_provider(provider_id, provider)

    def unregister_provider(self, provider_id):
        provider = self.decision_manager.provider(provider_id)
        if provider is not None and callable(getattr(provider, "shutdown", None)):
            provider.shutdown()
        self.decision_manager.unregister_provider(provider_id)

    def validate(self, raw_condition):
        errors, warnings, condition = validate_condition(
            raw_condition,
            available_provider_ids=self.available_provider_ids,
        )
        decision = condition.get("decision", {})
        provider_id = str(decision.get("provider_id", "fixed")).strip() or "fixed"
        if bool(decision.get("personalize_delivery")) or bool(decision.get("personalize_message")):
            provider = self.decision_manager.provider(provider_id)
            if provider is not None and callable(getattr(provider, "validate_condition", None)):
                errors.extend(provider.validate_condition(condition))
        return errors, warnings, condition

    def set_active(self, raw_condition):
        errors, warnings, condition = self.validate(raw_condition)
        if errors:
            return False, errors, warnings, condition
        if condition != self.active_condition:
            self.invalidate_external("condition_change")
        self.active_condition = copy.deepcopy(condition)
        self.last_warning_plan = None
        return True, [], warnings, copy.deepcopy(condition)

    def reset(self):
        self.invalidate_external("reset")
        self.last_warning_plan = None

    def activate_external_trial(self):
        provider_id = str(self.active_condition.get("decision", {}).get("provider_id", "fixed"))
        provider = self.decision_manager.provider(provider_id)
        if provider is not None and callable(getattr(provider, "activate_trial", None)):
            return provider.activate_trial()
        return None

    def invalidate_external(self, reason, simulation_time_s=0.0):
        for provider_id in sorted(self.available_provider_ids.difference({"fixed"})):
            provider = self.decision_manager.provider(provider_id)
            if provider is not None and callable(getattr(provider, "invalidate", None)):
                provider.invalidate(reason, simulation_time_s)

    def external_context_identity(self):
        provider_id = str(self.active_condition.get("decision", {}).get("provider_id", "fixed"))
        provider = self.decision_manager.provider(provider_id)
        if provider is None or not hasattr(provider, "epoch"):
            return None
        return int(provider.epoch), provider.trial_token

    def poll_external(self, simulation_time_s):
        provider_id = str(self.active_condition.get("decision", {}).get("provider_id", "fixed"))
        provider = self.decision_manager.provider(provider_id)
        identity = self.external_context_identity()
        if provider is None or identity is None or not callable(getattr(provider, "poll", None)):
            return None
        epoch, token = identity
        return provider.poll(
            current_condition=copy.deepcopy(self.active_condition), current_epoch=epoch,
            current_trial_token=token, simulation_time_s=float(simulation_time_s),
        )

    def complete_external(self, completion):
        provider = self.decision_manager.provider(completion.provider_id)
        try:
            plan = self.decision_manager.complete_external(completion, self.active_condition)
        except (RuntimeError, ValueError):
            if provider is not None and callable(getattr(provider, "mark_resolution_rejected", None)):
                provider.mark_resolution_rejected(completion, completion.base_plan.get("simulation_time_s", 0.0))
            raise
        self.last_warning_plan = copy.deepcopy(plan)
        if provider is not None and callable(getattr(provider, "mark_plan", None)):
            if getattr(completion, "research_binding", None) is not None:
                provider.mark_plan(completion, plan.get("simulation_time_s", 0.0), plan)
            else:
                provider.mark_plan(completion, plan.get("simulation_time_s", 0.0))
        return plan

    def drain_external_events(self):
        records = []
        for provider_id in sorted(self.available_provider_ids.difference({"fixed"})):
            provider = self.decision_manager.provider(provider_id)
            if provider is not None and callable(getattr(provider, "drain_events", None)):
                records.extend(provider.drain_events())
        return tuple(records)

    def mark_external_hmi_execution(self, completion, hmi_record, plan, simulation_time_s):
        provider = self.decision_manager.provider(completion.provider_id)
        if provider is not None and callable(getattr(provider, "mark_hmi_execution", None)):
            provider.mark_hmi_execution(completion, simulation_time_s, hmi_record, plan)

    def provider_readiness(self, provider_id):
        if str(provider_id) == "fixed":
            return {"status": "ready"}
        provider = self.decision_manager.provider(provider_id)
        if provider is None or not callable(getattr(provider, "readiness", None)):
            return {"status": "failed", "reason": "provider_unavailable"}
        return provider.readiness()

    def provider_monitor(self, provider_id):
        provider = self.decision_manager.provider(provider_id)
        if provider is None or not callable(getattr(provider, "monitor_snapshot", None)):
            return None
        return provider.monitor_snapshot()

    def shutdown(self, simulation_time_s=0.0):
        for provider_id in sorted(self.available_provider_ids.difference({"fixed"})):
            provider = self.decision_manager.provider(provider_id)
            if provider is not None and callable(getattr(provider, "shutdown", None)):
                provider.shutdown(simulation_time_s)

    def build_warning_plan(self, live_state, simulation_time_s, source="tor"):
        plan = self.decision_manager.build_plan(
            self.active_condition,
            live_state=live_state,
            simulation_time_s=simulation_time_s,
            source=source,
        )
        self.last_warning_plan = copy.deepcopy(plan)
        return plan

    def preview_plan(self, raw_condition, live_state, simulation_time_s):
        errors, _warnings, condition = self.validate(raw_condition)
        if errors:
            raise ValueError("; ".join(errors))
        provider_id = str(condition.get("decision", {}).get("provider_id", "fixed"))
        provider = self.decision_manager.provider(provider_id)
        if provider is not None and callable(getattr(provider, "begin", None)):
            raise RuntimeError("External decisions can only be requested by an active trial TOR.")
        return self.decision_manager.build_plan(
            condition,
            live_state=live_state,
            simulation_time_s=simulation_time_s,
            source="preview",
        )

    def snapshot(self):
        return {
            "active_condition": copy.deepcopy(self.active_condition),
            "available_provider_ids": sorted(self.available_provider_ids),
            "last_warning_plan": copy.deepcopy(self.last_warning_plan),
        }
