import copy


class EventScheduler:
    """One-shot time/perception event scheduler for experiment trials."""

    def __init__(self):
        self.events = []
        self.fired_ids = set()
        self.history = []

    def reset(self, events=None):
        self.events = copy.deepcopy(events or [])
        self.fired_ids = set()
        self.history = []

    def _triggered(self, trigger, simulation_time_s, perception):
        trigger_type = str(trigger.get("type", "time"))
        value = float(trigger.get("value", 0.0))

        if trigger_type == "time":
            return simulation_time_s >= value, value

        if trigger_type == "after_event":
            source_id = str(trigger.get("event_id", "tor"))
            source_time = None
            for record in reversed(self.history):
                if str(record.get("id")) == source_id:
                    source_time = float(record.get("time_s", 0.0))
                    break
            if source_time is None:
                return False, None
            fire_time = source_time + value
            return simulation_time_s >= fire_time, fire_time

        hazard = None
        if perception is not None:
            hazard = perception.get("primary_front_hazard")

        if trigger_type == "front_ttc_below":
            if hazard is None or hazard.get("ttc_s") is None:
                return False, None
            return float(hazard["ttc_s"]) <= value, simulation_time_s

        if trigger_type == "front_gap_below":
            if hazard is None or hazard.get("gap_m") is None:
                return False, None
            return float(hazard["gap_m"]) <= value, simulation_time_s

        return False, None

    def update(self, simulation_time_s, perception, manager):
        fired_now = []

        for index, event in enumerate(self.events):
            event_id = str(event.get("id") or f"event_{index + 1}")
            if event_id in self.fired_ids:
                continue
            if not bool(event.get("enabled", True)):
                continue

            fired, event_time = self._triggered(
                event.get("trigger", {}),
                float(simulation_time_s),
                perception,
            )
            if not fired:
                continue

            action = event.get("action", {})
            action_type = str(action.get("type", "marker"))

            if action_type == "traffic_speed_change":
                manager.command_traffic_speed(
                    target=str(action.get("target", "CenterFrontVehicle")),
                    target_speed_mps=float(action.get("target_speed_mps", 0.0)),
                    rate_mps2=float(action.get("rate_mps2", 4.0)),
                    event_time_s=float(event_time),
                )
                manager.mark_hazard(
                    float(event_time),
                    reason=f"event:{event_id}:traffic_speed_change",
                )

            elif action_type == "tor":
                manager.trigger_tor(
                    float(event_time),
                    release_automation=bool(action.get("release_automation", True)),
                    reason=f"event:{event_id}:tor",
                )

            elif action_type == "end_trial":
                manager.complete_trial(
                    float(event_time),
                    stop_timeline=bool(action.get("stop_timeline", True)),
                    reason=f"event:{event_id}:end_trial",
                )

            elif action_type == "marker":
                manager.mark_event(
                    float(event_time),
                    reason=f"event:{event_id}:marker",
                )

            self.fired_ids.add(event_id)
            record = {
                "id": event_id,
                "time_s": round(float(event_time), 4),
                "action_type": action_type,
            }
            self.history.append(record)
            fired_now.append(record)

            # Completing a trial can stop the timeline from inside the event.
            if action_type == "end_trial":
                break

        return fired_now

    def snapshot(self):
        return {
            "fired_ids": sorted(self.fired_ids),
            "history": copy.deepcopy(self.history),
        }
