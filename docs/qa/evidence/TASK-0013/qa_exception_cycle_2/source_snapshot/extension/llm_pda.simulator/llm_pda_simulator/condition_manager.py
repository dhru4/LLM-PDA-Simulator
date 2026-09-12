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
        self.decision_manager.unregister_provider(provider_id)

    def validate(self, raw_condition):
        return validate_condition(
            raw_condition,
            available_provider_ids=self.available_provider_ids,
        )

    def set_active(self, raw_condition):
        errors, warnings, condition = self.validate(raw_condition)
        if errors:
            return False, errors, warnings, condition
        self.active_condition = copy.deepcopy(condition)
        self.last_warning_plan = None
        return True, [], warnings, copy.deepcopy(condition)

    def reset(self):
        self.last_warning_plan = None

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
