import unittest

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

c = import_pure("device_contracts")
h = import_pure("device_hub")
s = import_pure("simulated_device_adapter")


def fixture(script=(), capacity=2, policy=c.LossPolicy.ABORT):
    descriptor = c.DeviceDescriptor(c.DeviceIdentity("sim.d", s.SimulatedInputAdapter.ADAPTER_ID, "sim", "a" * 64), "1.0.0", c.Direction.INPUT, (c.ChannelDescriptor("x", "u"),), supported_loss_policies=(policy,))
    binding = c.ExplicitBinding("b", "cap", descriptor, None, policy, capacity)
    adapter = s.SimulatedInputAdapter(descriptor, script, seed=1)
    return binding, adapter


class DeviceHubTests(unittest.TestCase):
    def test_reset_before_first_connect_accepts_current_epoch_and_rejects_old_epoch(self):
        script = (
            s.ScriptedSample(1, "x", "u", 10, value="current"),
            s.ScriptedSample(1, "x", "u", 11, value="old", fault="stale"),
        )
        binding, adapter = fixture(script)
        hub = h.DeviceHub((binding,), {"b": adapter})

        hub.reset()
        hub.connect()
        accepted = hub.update(c.StepContext(1, 1, 1, "validation", 1))

        self.assertEqual([record["value"] for record in accepted], ["current"])
        self.assertEqual(accepted[0]["reset_epoch"], hub.reset_epoch)
        rejected = [
            dict(event.details).get("reason")
            for event in hub.events()
            if event.event_type == "sample_rejected"
        ]
        self.assertEqual(rejected, ["reset_epoch_mismatch"])

    def test_single_ownership_and_idempotent_shutdown(self):
        binding, adapter = fixture()
        with self.assertRaises(h.DeviceHubError):
            h.DeviceHub((binding, binding), {"b": adapter})
        hub = h.DeviceHub((binding,), {"b": adapter})
        hub.connect()
        hub.close(); hub.close()
        self.assertTrue(hub.closed)

    def test_bounded_ordering_overflow_reset_and_one_shot_loss(self):
        script = tuple(s.ScriptedSample(1, "x", "u", n, value=n) for n in (2, 1, 3))
        binding, adapter = fixture(script, capacity=1)
        losses = []
        hub = h.DeviceHub((binding,), {"b": adapter}, loss_sink=losses.append)
        hub.connect()
        accepted = hub.update(c.StepContext(1, 1, 1, "validation", 0))
        self.assertEqual(len(accepted), 1)
        self.assertIn("overflow", [event.event_type for event in hub.events()])
        hub.mark_lost("b"); hub.mark_lost("b")
        self.assertEqual(losses, ["b"])
        hub.reset()
        self.assertEqual(hub.reset_epoch, 1)
        self.assertEqual(hub.drain(), ())

    def test_reconnect_requires_same_redacted_identity_and_advances_epoch(self):
        binding, adapter = fixture()
        hub = h.DeviceHub((binding,), {"b": adapter})
        hub.connect(); hub.mark_lost("b")
        hub.reconnect("b")
        connected = [event for event in hub.events() if event.event_type == "connected"]
        self.assertEqual([event.connection_epoch for event in connected], [1, 2])
        other = c.DeviceDescriptor(c.DeviceIdentity("other", s.SimulatedInputAdapter.ADAPTER_ID, "sim", "b" * 64), "1.0.0", c.Direction.INPUT, (c.ChannelDescriptor("x", "u"),))
        with self.assertRaises(h.DeviceHubError):
            hub.reconnect("b", s.SimulatedInputAdapter(other))


if __name__ == "__main__":
    unittest.main()
