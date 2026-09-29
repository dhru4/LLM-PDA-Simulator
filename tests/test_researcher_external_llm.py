from __future__ import annotations

import ast
import json
from pathlib import Path
import unittest

try:
    from _bootstrap import MODULE_DIR, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, import_pure


binding_module = import_pure("researcher_external_llm")
contracts = import_pure("external_llm_contracts")
condition_model = import_pure("condition_model")
sources = import_pure("external_llm_sources")


class RegistryBindingTests(unittest.TestCase):
    def setUp(self):
        self.registry = sources.default_registry()
        self.binding = binding_module.ResearcherExternalLLMBinding(
            self.registry.descriptors()
        )

    def test_groups_are_registry_derived_labeled_and_deterministic(self):
        groups = self.binding.groups()
        self.assertEqual(
            [group["source_id"] for group in groups],
            sorted(descriptor.source_id for descriptor in self.registry.descriptors()),
        )
        self.assertEqual(
            next(group for group in groups if group["source_id"] == "sim.ego.v1")["label"],
            "Ego Vehicle",
        )
        keys = [
            field["key"] for group in groups for field in group["fields"]
        ]
        self.assertIn("sim.front_vehicle.v1.ttc_s", keys)
        self.assertIn("prep.personalization.v1.profile_category_id", keys)
        self.assertIn("prep.scenario.v1.scenario_digest", keys)
        self.assertTrue(all(field["label"] for group in groups for field in group["fields"]))

    def test_future_descriptor_appears_without_inventory_changes_and_uses_fallback(self):
        future = contracts.DataSourceDescriptor(
            "lab.future_sensor.v1",
            "llm_pda_observation_future_sensor_v1",
            ("novel_metric", "quality_score"),
        )
        class FutureSource:
            descriptor = future

            def collect(self, _context):
                raise AssertionError("UI inventory must not collect live data")

        registry = sources.default_registry()
        registry.register(FutureSource())
        binding = binding_module.ResearcherExternalLLMBinding(
            registry.descriptors()
        )
        group = next(
            item for item in binding.groups()
            if item["source_id"] == "lab.future_sensor.v1"
        )
        self.assertEqual(group["label"], "Lab Future Sensor")
        self.assertEqual(
            [field["label"] for field in group["fields"]],
            ["Novel Metric", "Quality Score"],
        )
        condition = binding.apply_condition(
            condition_model.DEFAULT_CONDITION,
            selected_fields=("lab.future_sensor.v1.quality_score",),
            personalize_message=True,
            personalize_delivery=False,
        )
        selected = sources.parse_selection(condition["extensions"])
        self.assertEqual(
            selected,
            (sources.SourceSelection(
                "lab.future_sensor.v1", ("quality_score",)
            ),),
        )

    def test_read_and_influence_controls_are_separate_and_sorted(self):
        selected = (
            "sim.ego.v1.speed_mps",
            "sim.automation.v1.active",
            "sim.ego.v1.lane",
        )
        condition = self.binding.apply_condition(
            condition_model.DEFAULT_CONDITION,
            selected_fields=selected,
            personalize_message=True,
            personalize_delivery=False,
        )
        self.assertEqual(condition["decision"], {
            "provider_id": "external_llm",
            "personalize_delivery": False,
            "personalize_message": True,
        })
        self.assertEqual(
            condition["extensions"][sources.SELECTION_EXTENSION_KEY]["sources"],
            [
                {"source_id": "sim.automation.v1", "fields": ["active"]},
                {"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps"]},
            ],
        )
        read_only = self.binding.apply_condition(
            condition_model.DEFAULT_CONDITION,
            selected_fields=selected,
            personalize_message=False,
            personalize_delivery=False,
        )
        self.assertEqual(read_only["decision"]["provider_id"], "fixed")
        self.assertTrue(
            read_only["extensions"][sources.SELECTION_EXTENSION_KEY]["sources"]
        )

    def test_incomplete_authorization_and_unknown_field_fail_closed(self):
        settings = {
            "enabled": True,
            "endpoint": "https://gateway.invalid/decision",
            "model": "deployment",
            "timeout_s": 2.0,
            "minimum_interval_s": 1.0,
        }
        with self.assertRaisesRegex(ValueError, "Warning Authorization"):
            binding_module.validate_start_configuration(
                settings,
                selected_fields=("sim.ego.v1.speed_mps",),
                personalize_message=False,
                personalize_delivery=False,
            )
        with self.assertRaisesRegex(ValueError, "Data sent"):
            binding_module.validate_start_configuration(
                settings,
                selected_fields=(),
                personalize_message=True,
                personalize_delivery=False,
            )
        with self.assertRaisesRegex(ValueError, "Unknown selected"):
            binding_module.selection_extension(
                self.registry.descriptors(), ("sim.ego.v1.secret_field",)
            )


class ReadinessAndRedactionTests(unittest.TestCase):
    def test_readiness_wording_is_truthful_and_no_network_claim_is_explicit(self):
        ready = binding_module.readiness_view(True, {"status": "ready"})
        self.assertEqual(ready["label"], "Ready")
        self.assertIn("first authorized TOR", ready["detail"])
        disabled = binding_module.readiness_view(False, None)
        self.assertEqual(disabled["label"], "Not Configured")
        self.assertIn("no endpoint was contacted", disabled["detail"])
        failed = binding_module.readiness_view(
            True, {"status": "failed", "reason": "credential_unavailable"}
        )
        self.assertEqual(failed["label"], "Error")
        self.assertNotIn("CANARY", json.dumps(failed))

    def test_monitor_and_details_defensively_redact_forbidden_metadata(self):
        raw = {
            "enabled": True,
            "readiness": {"status": "ready", "provider_id": "CANARY_PROVIDER"},
            "last_request": {
                "correlation_id": "corr", "sequence": 9,
                "credential_ref": "CANARY_REF", "headers": {"Authorization": "CANARY"},
                "observations": {"sim.ego.v1": {"values": {"speed_mps": 12.0}}},
            },
            "last_result": {
                "status": "accepted", "latency_ms": 4.5,
                "config_digest": "CANARY_DIGEST",
                "proposal": {"message": {"text": "VALIDATED"}},
            },
        }
        view = binding_module.redacted_monitor(raw)
        raw["last_request"]["observations"]["sim.ego.v1"]["values"]["speed_mps"] = 99
        text = json.dumps(view, sort_keys=True)
        for forbidden in (
            "CANARY", "credential_ref", "headers", "provider_id", "config_digest",
        ):
            self.assertNotIn(forbidden, text)
        self.assertIn("12.0", text)
        self.assertIn("correlation corr", binding_module.format_monitor(view))
        self.assertNotIn("CANARY", binding_module.detail_json(raw))


class PanelSourceContractTests(unittest.TestCase):
    def test_one_collapsed_section_and_separate_researcher_controls(self):
        source = (MODULE_DIR / "scenario_editor.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        self.assertEqual(source.count('"External LLM / AI Integration"'), 1)
        self.assertIn(
            'with ui.CollapsableFrame(\n                "External LLM / AI Integration", collapsed=True',
            source,
        )
        for label in (
            "Enable External LLM", "Data sent to LLM",
            "LLM Role / Warning Authorization",
            "Allow LLM to personalize warning message",
            "Allow LLM to select warning modality",
            "Test Connection", "View Last Request", "View Last Response / Result",
        ):
            self.assertIn(label, source)
        self.assertIn("self._external_binding.groups()", source)
        self.assertEqual(source.count("create_subscription_to_pop("), 1)
        imported = {
            (node.module, alias.name)
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
            for alias in node.names
        }
        self.assertIn(
            ("researcher_external_llm", "ResearcherExternalLLMBinding"), imported
        )

    def test_binding_is_pure_and_connector_has_no_ui_or_perception_import(self):
        binding_source = (
            MODULE_DIR / "researcher_external_llm.py"
        ).read_text(encoding="utf-8")
        binding_tree = ast.parse(binding_source)
        roots = set()
        for node in ast.walk(binding_tree):
            if isinstance(node, ast.Import):
                roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                roots.add(node.module.split(".", 1)[0])
        self.assertTrue(roots.isdisjoint({"omni", "pxr", "carb"}))
        connector = (MODULE_DIR / "external_llm_connector.py").read_text(encoding="utf-8")
        self.assertNotIn("omni.ui", connector)
        self.assertNotIn("perception", connector)


if __name__ == "__main__":
    unittest.main()
