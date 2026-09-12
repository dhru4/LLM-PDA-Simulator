import unittest
from _bootstrap import import_pure

m = import_pure("condition_model")


class ConditionModelTests(unittest.TestCase):
    def test_fixed_provider_cannot_claim_personalization(self):
        c = m.deep_copy_default_condition()
        c["decision"]["personalize_delivery"] = True
        errors, _, _ = m.validate_condition(c, {"fixed"})
        self.assertTrue(any("Personalization is enabled" in e for e in errors))

    def test_unknown_modality_is_preserved(self):
        c = m.deep_copy_default_condition()
        c["warning"]["modalities"]["future_speech"] = {"enabled": True, "voice": "x"}
        n = m.normalize_condition(c)
        self.assertIn("future_speech", n["warning"]["modalities"])

    def test_factor_tag_round_trip(self):
        tags = m.parse_factor_tags("delivery=visual_audio; message=fixed; pilot")
        self.assertEqual(tags["delivery"], "visual_audio")
        self.assertEqual(tags["message"], "fixed")
        self.assertIs(tags["pilot"], True)

    def test_invalid_audio_frequency_is_rejected(self):
        c = m.deep_copy_default_condition()
        c["warning"]["enabled"] = True
        c["warning"]["modalities"]["auditory_tone"]["enabled"] = True
        c["warning"]["modalities"]["auditory_tone"]["frequency_hz"] = 50
        errors, _, _ = m.validate_condition(c, {"fixed"})
        self.assertTrue(any("frequency" in e.lower() for e in errors))


if __name__ == "__main__":
    unittest.main()
