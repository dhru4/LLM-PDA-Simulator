from __future__ import annotations

from dataclasses import FrozenInstanceError
import unittest

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure


m = import_pure("platform_runtime")


class FakeManager:
    def __init__(self, stage):
        self.stage = stage
        self.shutdown_count = 0
        self.trace = []
        self.is_applied = False
        self.active_scenario = None

    def shutdown(self):
        self.shutdown_count += 1

    def prepare_trial(self, scenario, condition=None, *, runtime_mode=None):
        self.trace.append(("prepare_trial", scenario, condition))
        self.is_applied = True
        self.active_scenario = scenario
        return True, [], [], {}

    def run(self, experiment_context=None):
        self.trace.append(("run", experiment_context))

    def reset_trial(self):
        self.trace.append(("reset_trial",))
        return True

    def abort_trial(self):
        self.trace.append(("abort_trial",))

    def complete_trial(self, **kwargs):
        self.trace.append(("complete_trial", kwargs))

    def configure_device_hub(self, bindings, adapters, *, mappings=None, host_clock=None):
        self.trace.append(("configure_devices", tuple(bindings), adapters, mappings, host_clock))


class PlatformRuntimeLifecycleTests(unittest.TestCase):
    def test_device_configuration_is_additive_and_pre_arm_only(self):
        manager = FakeManager(object())
        runtime = m.PlatformRuntime.for_stage(object(), manager_factory=lambda stage: manager)
        runtime.configure_devices((), {}, host_clock=lambda: 1)
        self.assertEqual(manager.trace[0][0], "configure_devices")
        runtime.compatibility_prepare({"scenario_name": "s"}, {"condition_id": "c"})
        with self.assertRaises(m.CommandRejectedError):
            runtime.configure_devices((), {})

    def test_runtime_owns_one_manager_and_shutdown_is_idempotent(self):
        created = []

        def factory(stage):
            manager = FakeManager(stage)
            created.append(manager)
            return manager

        runtime = m.PlatformRuntime.for_stage(object(), manager_factory=factory)
        self.assertEqual(len(created), 1)
        self.assertTrue(runtime.status().manager_attached)

        runtime.shutdown()
        runtime.shutdown()

        self.assertEqual(len(created), 1)
        self.assertEqual(created[0].shutdown_count, 1)
        self.assertFalse(runtime.status().manager_attached)
        self.assertTrue(runtime.status().closed)

    def test_illegal_transitions_and_unsupported_pause_fail_closed(self):
        runtime = m.PlatformRuntime()
        before = runtime.status()
        with self.assertRaises(m.CommandRejectedError):
            runtime.validate()
        with self.assertRaises(m.UnsupportedCommandError):
            runtime.pause()
        self.assertEqual(runtime.status(), before)
        self.assertEqual(runtime.events(), ())

        runtime.load()
        with self.assertRaises(m.CommandRejectedError):
            runtime.arm("0" * 64, runtime_mode=m.RuntimeMode.PARTICIPANT)
        self.assertEqual(runtime.status().state, m.RuntimeState.LOADED)
        self.assertEqual(len(runtime.events()), 1)

    def test_reset_advances_epoch_and_events_are_ordered_immutable(self):
        manager = FakeManager(object())
        runtime = m.PlatformRuntime.for_stage(
            manager.stage, manager_factory=lambda stage: manager
        )
        runtime.compatibility_prepare({"scenario_name": "s"}, {"condition_id": "c"})
        runtime.compatibility_start({"trial_number": 1})
        runtime.compatibility_reset()

        status = runtime.status()
        events = runtime.events()
        self.assertEqual(status.epoch, 1)
        self.assertEqual(status.state, m.RuntimeState.ARMED)
        self.assertIsInstance(events, tuple)
        self.assertEqual([event.sequence for event in events], [1, 2, 3])
        self.assertEqual([event.epoch for event in events], [0, 0, 1])
        with self.assertRaises(FrozenInstanceError):
            events[0].sequence = 9
        with self.assertRaises(AttributeError):
            events.append(events[0])

    def test_exact_digest_arm_and_post_arm_mutation_are_rejected(self):
        runtime = m.PlatformRuntime()
        runtime.load()
        runtime.validate()
        runtime.preflight()
        runtime.select_runtime_mode(m.RuntimeMode.PARTICIPANT)
        runtime.resolve("a" * 64, m.RuntimeMode.PARTICIPANT)
        with self.assertRaises(m.CommandRejectedError):
            runtime.arm("b" * 64, runtime_mode=m.RuntimeMode.PARTICIPANT)
        self.assertEqual(runtime.status().state, m.RuntimeState.RESOLVED)
        runtime.arm("a" * 64, runtime_mode=m.RuntimeMode.PARTICIPANT)
        with self.assertRaises(m.CommandRejectedError):
            runtime.resolve("c" * 64, m.RuntimeMode.PARTICIPANT)
        self.assertEqual(runtime.status().plan_digest, "a" * 64)


if __name__ == "__main__":
    unittest.main()
