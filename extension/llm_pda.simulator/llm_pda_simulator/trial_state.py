import copy


class TrialState:
    IDLE = "IDLE"
    READY = "READY"
    AUTOMATED_DRIVING = "AUTOMATED_DRIVING"
    HAZARD = "HAZARD"
    TOR = "TOR"
    MANUAL_DRIVING = "MANUAL_DRIVING"
    COMPLETE = "COMPLETE"
    ABORTED = "ABORTED"


class TrialStateMachine:
    """Small explicit trial state machine with a reproducible transition history."""

    def __init__(self):
        self.state = TrialState.IDLE
        self.last_event = None
        self.history = []
        self.reset()

    def reset(self, ready=False, time_s=0.0, reason="reset"):
        self.state = TrialState.READY if ready else TrialState.IDLE
        self.last_event = reason
        self.history = []
        self._record(time_s, self.state, reason)

    def _record(self, time_s, state, reason):
        self.history.append(
            {
                "time_s": round(float(time_s), 4),
                "state": str(state),
                "reason": str(reason),
            }
        )
        self.last_event = str(reason)

    def transition(self, new_state, time_s, reason):
        if self.state == new_state:
            return
        self.state = str(new_state)
        self._record(time_s, self.state, reason)

    def start(self, time_s, automated=True):
        self.transition(
            TrialState.AUTOMATED_DRIVING if automated else TrialState.MANUAL_DRIVING,
            time_s,
            "trial_started",
        )

    def hazard(self, time_s, reason="hazard_triggered"):
        if self.state not in (TrialState.COMPLETE, TrialState.ABORTED):
            self.transition(TrialState.HAZARD, time_s, reason)

    def tor(self, time_s, reason="tor_triggered"):
        if self.state not in (TrialState.COMPLETE, TrialState.ABORTED):
            self.transition(TrialState.TOR, time_s, reason)

    def manual(self, time_s, reason="manual_control"):
        if self.state not in (TrialState.COMPLETE, TrialState.ABORTED):
            self.transition(TrialState.MANUAL_DRIVING, time_s, reason)

    def complete(self, time_s, reason="trial_complete"):
        self.transition(TrialState.COMPLETE, time_s, reason)

    def abort(self, time_s, reason="trial_aborted"):
        self.transition(TrialState.ABORTED, time_s, reason)

    def snapshot(self):
        return {
            "state": self.state,
            "last_event": self.last_event,
            "history": copy.deepcopy(self.history),
        }
