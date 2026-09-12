import unittest
from _bootstrap import import_pure

ts = import_pure("trial_state")


class TrialStateTests(unittest.TestCase):
    def test_standard_transition_sequence(self):
        sm = ts.TrialStateMachine()
        sm.reset(ready=True, time_s=0.0)
        sm.start(0.0, automated=True)
        sm.hazard(6.0)
        sm.tor(10.0)
        sm.manual(10.01)
        sm.complete(22.0)
        states = [x["state"] for x in sm.history]
        self.assertEqual(states, [
            ts.TrialState.READY,
            ts.TrialState.AUTOMATED_DRIVING,
            ts.TrialState.HAZARD,
            ts.TrialState.TOR,
            ts.TrialState.MANUAL_DRIVING,
            ts.TrialState.COMPLETE,
        ])

    def test_hazard_cannot_reopen_completed_trial(self):
        sm = ts.TrialStateMachine()
        sm.complete(5.0)
        sm.hazard(6.0)
        self.assertEqual(sm.state, ts.TrialState.COMPLETE)


if __name__ == "__main__":
    unittest.main()
