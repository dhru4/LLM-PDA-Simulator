import unittest
from _bootstrap import import_pure

es = import_pure("event_scheduler")


class FakeManager:
    def __init__(self):
        self.calls = []
    def command_traffic_speed(self, **kwargs): self.calls.append(("speed", kwargs))
    def mark_hazard(self, *args, **kwargs): self.calls.append(("hazard", args, kwargs))
    def trigger_tor(self, *args, **kwargs): self.calls.append(("tor", args, kwargs))
    def complete_trial(self, *args, **kwargs): self.calls.append(("end", args, kwargs))
    def mark_event(self, *args, **kwargs): self.calls.append(("marker", args, kwargs))


class EventSchedulerTests(unittest.TestCase):
    def test_time_event_fires_once(self):
        scheduler = es.EventScheduler()
        scheduler.reset([{
            "id": "hazard", "enabled": True,
            "trigger": {"type": "time", "value": 6.0},
            "action": {"type": "marker"},
        }])
        manager = FakeManager()
        self.assertEqual(scheduler.update(5.9, {}, manager), [])
        self.assertEqual(len(scheduler.update(6.0, {}, manager)), 1)
        self.assertEqual(scheduler.update(7.0, {}, manager), [])

    def test_tor_then_after_event_uses_tor_time(self):
        scheduler = es.EventScheduler()
        scheduler.reset([
            {
                "id": "tor", "enabled": True,
                "trigger": {"type": "front_ttc_below", "value": 5.0},
                "action": {"type": "tor", "release_automation": True},
            },
            {
                "id": "trial_end", "enabled": True,
                "trigger": {"type": "after_event", "event_id": "tor", "value": 12.0},
                "action": {"type": "end_trial", "stop_timeline": True},
            },
        ])
        manager = FakeManager()
        perception = {"primary_front_hazard": {"ttc_s": 4.9, "gap_m": 20.0}}
        fired = scheduler.update(14.2, perception, manager)
        self.assertEqual([x["id"] for x in fired], ["tor"])
        self.assertEqual(scheduler.update(26.19, perception, manager), [])
        fired = scheduler.update(26.2, perception, manager)
        self.assertEqual([x["id"] for x in fired], ["trial_end"])
        self.assertAlmostEqual(fired[0]["time_s"], 26.2, places=4)


if __name__ == "__main__":
    unittest.main()
