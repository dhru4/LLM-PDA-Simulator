import unittest
from app_identity import is_expected_desktop_app
class AppIdentityTests(unittest.TestCase):
    def test_exact_pinned_desktop_stem(self):
        self.assertTrue(is_expected_desktop_app('llmpda.sim'))
    def test_wrong_xr_application(self):
        self.assertFalse(is_expected_desktop_app('llmpda.sim.xr'))
    def test_wrong_desktop_or_path_suffix(self):
        for value in ('other.sim','llmpda.sim.kit','path/llmpda.sim',None,True):
            self.assertFalse(is_expected_desktop_app(value))
if __name__ == '__main__': unittest.main(verbosity=2)
