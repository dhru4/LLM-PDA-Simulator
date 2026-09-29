"""Independent TASK-0017 response-gate adversarial probes.

QA-only evidence: this file is not an implementation or production test asset.
"""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tests"))

from test_external_llm_provider import (  # noqa: E402
    EchoConnector,
    Secret,
    base_plan,
    condition,
    observation,
    p,
    raw_config,
)


class RequiredScopeNullOutputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.providers = []
        self.next_id = 0

    def tearDown(self):
        for provider in reversed(self.providers):
            if provider.worker_alive:
                provider.shutdown()
        self.temp.cleanup()

    def make_provider(self, proposal):
        self.next_id += 1

        def ids():
            self.next_id += 1
            return f"qa-id-{self.next_id}"

        provider = p.ExternalLLMProvider(
            raw_config(),
            connector=EchoConnector(proposal=proposal),
            secret_provider=Secret(),
            id_factory=ids,
            diagnostic_dir=Path(self.temp.name),
            shutdown_margin_s=0.2,
        )
        self.providers.append(provider)
        provider.activate_trial()
        return provider

    def drain(self, provider, active_condition):
        deadline = time.monotonic() + 1.0
        while time.monotonic() < deadline:
            completion = provider.poll(
                current_condition=active_condition,
                current_epoch=provider.epoch,
                current_trial_token=provider.trial_token,
                simulation_time_s=2.1,
            )
            if completion is not None or provider._pending is None:
                return completion
            time.sleep(0.005)
        self.fail("provider completion did not drain")

    def test_required_message_scope_rejects_json_null(self):
        provider = self.make_provider({"message": None})
        active = condition(delivery=False, message=True)
        self.assertTrue(
            provider.begin(
                base_plan=base_plan(),
                live_state=observation(provider),
                condition=active,
                scopes={"delivery": False, "message": True},
            )
        )
        completion = self.drain(provider, active)
        self.assertIsNone(
            completion,
            "required personalized-message output set to null must fail closed; "
            "otherwise fixed message content is silently retained",
        )

    def test_required_delivery_scope_rejects_json_null(self):
        provider = self.make_provider({"modalities": None})
        active = condition(delivery=True, message=False)
        pending_plan = base_plan()
        pending_plan["provenance"].update(
            {"personalize_delivery": True, "personalize_message": False}
        )
        self.assertTrue(
            provider.begin(
                base_plan=pending_plan,
                live_state=observation(provider),
                condition=active,
                scopes={"delivery": True, "message": False},
            )
        )
        completion = self.drain(provider, active)
        self.assertIsNone(
            completion,
            "required personalized-delivery output set to null must fail closed; "
            "otherwise fixed modalities are silently retained",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
