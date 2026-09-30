import copy


class LiveState:
    """Single in-memory state for logger/event/HMI/LLM consumers."""

    def __init__(self):
        self._sequence = 0
        self._state = None
        self.reset()

    def reset(self, scenario_name=None, trial_state="IDLE"):
        self._sequence = 0
        self._state = {
            "schema": "llmpda_live_state_v2",
            "sequence": 0,
            "simulation_time_s": 0.0,
            "scenario": {
                "name": scenario_name,
                "running": False,
            },
            "trial": {
                "state": trial_state,
                "last_event": None,
                "events_fired": [],
            },
            "ego_control": {
                "automation_active": False,
            },
            "perception": None,
        }

    def update_context(
        self,
        scenario_name=None,
        simulation_time_s=None,
        running=None,
        automation_active=None,
        trial_state=None,
        last_event=None,
        events_fired=None,
    ):
        if scenario_name is not None:
            self._state["scenario"]["name"] = str(scenario_name)
        if simulation_time_s is not None:
            self._state["simulation_time_s"] = float(simulation_time_s)
        if running is not None:
            self._state["scenario"]["running"] = bool(running)
        if automation_active is not None:
            self._state["ego_control"]["automation_active"] = bool(automation_active)
        if trial_state is not None:
            self._state["trial"]["state"] = str(trial_state)
        if last_event is not None:
            self._state["trial"]["last_event"] = str(last_event)
        if events_fired is not None:
            self._state["trial"]["events_fired"] = list(events_fired)

    def update_perception(
        self,
        perception,
        scenario_name,
        simulation_time_s,
        running,
        automation_active,
        trial_state,
        last_event,
        events_fired,
    ):
        self._sequence += 1
        self._state["sequence"] = self._sequence
        self.update_context(
            scenario_name=scenario_name,
            simulation_time_s=simulation_time_s,
            running=running,
            automation_active=automation_active,
            trial_state=trial_state,
            last_event=last_event,
            events_fired=events_fired,
        )
        self._state["perception"] = copy.deepcopy(perception)

    def snapshot(self):
        return copy.deepcopy(self._state)
