import ast
from dataclasses import FrozenInstanceError
import math
from pathlib import Path
import unittest

from _bootstrap import MODULE_DIR, import_pure

c = import_pure("external_llm_contracts")


class ExternalLLMContractTests(unittest.TestCase):
    def test_contract_module_has_no_runtime_or_transport_imports(self):
        tree = ast.parse((Path(MODULE_DIR) / "external_llm_contracts.py").read_text(encoding="utf-8"))
        roots = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                roots.add(node.module.split(".", 1)[0])
        self.assertTrue(roots.isdisjoint({"omni", "pxr", "carb", "socket", "http", "requests"}))

    def test_context_and_sample_are_frozen_defensive_and_finite(self):
        perception = {"ego": {"speed_mps": 4.0}}
        context = c.ObservationContext.create(
            simulation_time_s=1.0, live_state_sequence=2, epoch=3, trial_token="trial",
            perception=perception, automation={}, trial={}, runtime={},
        )
        perception["ego"]["speed_mps"] = 99.0
        self.assertEqual(context.perception["ego"]["speed_mps"], 4.0)
        with self.assertRaises(FrozenInstanceError):
            context.epoch = 4
        descriptor = c.DataSourceDescriptor("future.v1", "future_schema_v1", ("value",))
        sample = c.ObservationSample.create(descriptor, 1.0, 2, {"value": 5.0})
        copy_values = dict(sample.values)
        copy_values["value"] = 8.0
        self.assertEqual(sample.values["value"], 5.0)
        with self.assertRaises(ValueError):
            c.ObservationSample.create(descriptor, 1.0, 2, {"value": math.nan})

    def test_canonical_request_is_stable_bounded_and_separated(self):
        first = c.LLMRequestV1.create(
            {"b": 2, "a": 1}, {"authorized_scopes": {"message": True}},
            {"future.v1": {"schema": "future_schema_v1", "values": {"x": 1}}},
        )
        second = c.LLMRequestV1.create(
            {"a": 1, "b": 2}, {"authorized_scopes": {"message": True}},
            {"future.v1": {"values": {"x": 1}, "schema": "future_schema_v1"}},
        )
        self.assertEqual(first.canonical_bytes(), second.canonical_bytes())
        self.assertEqual(first.digest, second.digest)
        body = first.to_dict()
        self.assertEqual(set(body), {"schema", "metadata", "decision_context", "observations"})
        with self.assertRaises(ValueError):
            first.canonical_bytes(10)

    def test_event_contract_is_allowlisted(self):
        record = c.LLMEventRecord("submit", 1.0, correlation_id="c", epoch=1)
        self.assertEqual(record.to_dict()["event_type"], "submit")
        with self.assertRaises(ValueError):
            c.LLMEventRecord("raw_response", 1.0)


if __name__ == "__main__":
    unittest.main()
