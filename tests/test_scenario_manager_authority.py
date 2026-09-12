from __future__ import annotations

from pathlib import Path
import subprocess
import unittest

try:
    from _bootstrap import MODULE_DIR, ROOT
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, ROOT


MANAGER = MODULE_DIR / "scenario_manager.py"
BASELINE = "9f66be61d9e4de717089d8ed69fd8db77d9be4b3"


def method_source(source, name):
    start = source.index(f"    def {name}(")
    next_method = source.find("\n    def ", start + 5)
    return source[start:] if next_method < 0 else source[start:next_method]


class ScenarioManagerAuthorityWiringTests(unittest.TestCase):
    def test_one_device_hub_uses_existing_update_subscription_and_ordering(self):
        source = MANAGER.read_text(encoding="utf-8")
        self.assertEqual(source.count("self.device_hub = DeviceHub("), 2)
        self.assertEqual(source.count("create_subscription_to_pop("), 1)
        update = method_source(source, "_on_update")
        self.assertLess(update.index("self.event_scheduler.update("), update.index("self.device_hub.update("))
        self.assertLess(update.index("self.device_hub.update("), update.index("self.logger.update("))

    def test_all_ego_mutation_routes_through_single_authority(self):
        source = MANAGER.read_text(encoding="utf-8")
        self.assertEqual(source.count("EgoControlAuthority("), 1)
        for mutation in (
            "reset(", "start_automation(", "release_to_manual(",
            "update(", "shutdown(",
        ):
            self.assertNotIn(f"self.ego_controller.{mutation}", source)
        for required in (
            "self.ego_authority.reset(",
            "self.ego_authority.start_automation(",
            "self.ego_authority.release_to_manual(",
            "self.ego_authority.update(",
            "self.ego_authority.shutdown(",
        ):
            self.assertIn(required, source)

    def test_actor_registry_has_one_ego_authority_owner_per_epoch(self):
        source = MANAGER.read_text(encoding="utf-8")
        self.assertNotIn("legacy-ego-controller", source)
        self.assertEqual(source.count('"ego", "ego", EGO_PATH, EgoControlAuthority.OWNER_ID'), 1)
        reset = method_source(source, "_reset_world_ownership")
        self.assertLess(reset.index("self.actor_ownership.reset_epoch()"), reset.index("self.ego_authority.advance_epoch("))
        self.assertLess(reset.index("self.ego_authority.advance_epoch("), reset.index("self.ego_authority.bind_actor_authorization("))

    def test_direct_prepare_rejects_active_runtime_mode_change(self):
        source = MANAGER.read_text(encoding="utf-8")
        prepare = method_source(source, "prepare_trial")
        self.assertIn("self.timeline.is_playing() or self.logger.active", prepare)
        self.assertIn("and mode != self.runtime_mode", prepare)
        self.assertLess(
            prepare.index("raise RuntimeError"),
            prepare.index("self.ego_authority.clear_source_authority()"),
        )


class ScenarioManagerControlParityTests(unittest.TestCase):
    def test_automation_manual_tor_reset_and_abort_parity(self):
        source = MANAGER.read_text(encoding="utf-8")
        run = method_source(source, "run")
        self.assertLess(run.index("self.reset_all()"), run.index("self.ego_authority.start_automation("))
        self.assertLess(run.index("self.ego_authority.start_automation("), run.index("self.trial_state.start("))
        self.assertIn("self.ego_authority.release_to_manual(", run)
        tor = method_source(source, "trigger_tor")
        self.assertLess(tor.index("self.trial_state.tor("), tor.index("self.ego_authority.request_takeover("))
        self.assertLess(tor.index("self.ego_authority.request_takeover("), tor.index("if release_automation:"))
        self.assertLess(tor.index("self._flush_ego_provenance()"), tor.index("if release_automation:"))
        self.assertIn("self._pending_manual_after_tor = True", tor)
        update = method_source(source, "_on_update")
        self.assertLess(update.index("self.trial_state.manual("), update.index("self.simulation_time += dt"))
        self.assertLess(update.index("self.simulation_time += dt"), update.index("self.ego_authority.update("))
        reset = method_source(source, "reset_all")
        self.assertLess(reset.index("self._reset_world_ownership()"), reset.index("self.ego_authority.reset("))
        abort = method_source(source, "abort_trial")
        self.assertLess(abort.index("self.ego_authority.release_to_manual("), abort.index("self.trial_state.abort("))


class ProtectedDomainTests(unittest.TestCase):
    def test_protected_runtime_domains_are_unchanged(self):
        protected = [
            "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
            "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
            "extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py",
            "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
            "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
            "extension/llm_pda.simulator/llm_pda_simulator/condition_manager.py",
            "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
            "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
            "extension/llm_pda.simulator/llm_pda_simulator/trial_state.py",
            "extension/llm_pda.simulator/llm_pda_simulator/event_scheduler.py",
        ]
        result = subprocess.run(
            ["git", "diff", "--quiet", BASELINE, "--", *protected], cwd=ROOT
        )
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
