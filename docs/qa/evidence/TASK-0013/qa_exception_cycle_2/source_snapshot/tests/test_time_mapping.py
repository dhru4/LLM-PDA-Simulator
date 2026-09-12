import unittest

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

c = import_pure("device_contracts")
m = import_pure("time_mapping")


def mapping(**changes):
    values = dict(source_domain=c.ClockDomain.DEVICE, target_domain=c.ClockDomain.SIMULATION,
        source_anchor_ns=100, target_anchor_ns=1000, numerator=3, denominator=2,
        revision=1, connection_epoch=1, reset_epoch=0, valid_from_ns=0,
        valid_until_ns=200, maximum_extrapolation_ns=10, base_uncertainty_ns=4,
        drift_uncertainty_ppb=1_000_000)
    values.update(changes)
    return c.ClockMapping(**values)


class TimeMappingTests(unittest.TestCase):
    def test_half_even_and_integer_mapping(self):
        self.assertEqual(m.round_half_even_ratio(1, 2), 0)
        self.assertEqual(m.round_half_even_ratio(3, 2), 2)
        result = m.map_timestamp(101, 9000, mapping(), connection_epoch=1, reset_epoch=0)
        self.assertTrue(result.valid)
        self.assertEqual(result.mapped_timestamp_ns, 1002)
        self.assertEqual(result.uncertainty_ns, 5)

    def test_invalid_mapping_never_fabricates_target_time(self):
        for kwargs, reason in (({"mapping": None}, "mapping_unavailable"), ({"mapping": mapping(healthy=False)}, "mapping_unhealthy")):
            result = m.map_timestamp(101, 9000, kwargs["mapping"], connection_epoch=1, reset_epoch=0)
            self.assertFalse(result.valid)
            self.assertIsNone(result.mapped_timestamp_ns)
            self.assertEqual(result.reason, reason)

    def test_epoch_revision_and_interval_fail_closed(self):
        self.assertEqual(m.map_timestamp(999, 1, mapping(), connection_epoch=1, reset_epoch=0).reason, "mapping_interval_exceeded")
        self.assertEqual(m.map_timestamp(100, 1, mapping(), connection_epoch=2, reset_epoch=0).reason, "connection_epoch_mismatch")
        self.assertEqual(m.map_timestamp(100, 1, mapping(), connection_epoch=1, reset_epoch=0, expected_revision=2).reason, "mapping_revision_mismatch")

    def test_composition_reduces_ratio_and_scales_uncertainty_conservatively(self):
        second = c.ClockMapping(c.ClockDomain.SIMULATION, c.ClockDomain.HOST_MONOTONIC,
            1000, 5000, 2, 1, 2, 1, 0, 900, 1200, 10, 3, 2)
        composed = m.compose_mappings(mapping(), second, revision=3)
        self.assertEqual((composed.numerator, composed.denominator), (3, 1))
        self.assertEqual(composed.base_uncertainty_ns, 11)


if __name__ == "__main__":
    unittest.main()
