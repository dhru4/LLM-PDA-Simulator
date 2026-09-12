import unittest

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

c = import_pure("device_contracts")
m = import_pure("simulated_device_adapter")


def fixtures(script):
    descriptor = c.DeviceDescriptor(c.DeviceIdentity("sim.d", m.SimulatedInputAdapter.ADAPTER_ID, "sim", "a" * 64), "1.0.0", c.Direction.INPUT, (c.ChannelDescriptor("x", "u"),))
    binding = c.ExplicitBinding("b", "cap", descriptor, None, c.LossPolicy.ABORT, 8)
    adapter = m.SimulatedInputAdapter(descriptor, script, seed=7)
    adapter.configure(binding)
    adapter.connect()
    return adapter


class SimulatedAdapterTests(unittest.TestCase):
    def test_reset_before_first_connect_sets_emitted_epoch(self):
        descriptor = c.DeviceDescriptor(c.DeviceIdentity("sim.d", m.SimulatedInputAdapter.ADAPTER_ID, "sim", "a" * 64), "1.0.0", c.Direction.INPUT, (c.ChannelDescriptor("x", "u"),))
        binding = c.ExplicitBinding("b", "cap", descriptor, None, c.LossPolicy.ABORT, 8)
        adapter = m.SimulatedInputAdapter(
            descriptor, (m.ScriptedSample(1, "x", "u", 10, value=1),), seed=7
        )
        adapter.reset(1)
        adapter.configure(binding)
        health = adapter.connect()
        sample = adapter.poll(c.StepContext(1, 1, 2, "validation", 1))[0]
        self.assertEqual(health.reset_epoch, 1)
        self.assertEqual(sample.reset_epoch, 1)

    def test_seeded_values_and_reset_are_reproducible(self):
        script = (m.ScriptedSample(1, "x", "u", 10),)
        adapter = fixtures(script)
        context = c.StepContext(1, 1, 2, "validation", 0)
        first = adapter.poll(context)[0].value
        adapter.reset(1)
        second = adapter.poll(c.StepContext(1, 1, 2, "validation", 1))[0].value
        self.assertEqual(first, second)

    def test_disconnect_and_exception_are_explicit(self):
        adapter = fixtures((m.ScriptedSample(1, "x", "u", 1, fault="disconnect"),))
        with self.assertRaises(m.SimulatedDeviceDisconnected):
            adapter.poll(c.StepContext(1, 1, 1, "validation", 0))
        adapter = fixtures((m.ScriptedSample(1, "x", "u", 1, fault="exception"),))
        with self.assertRaisesRegex(RuntimeError, "scripted_adapter_exception"):
            adapter.poll(c.StepContext(1, 1, 1, "validation", 0))


if __name__ == "__main__":
    unittest.main()
