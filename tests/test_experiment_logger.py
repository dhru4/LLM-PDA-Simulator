import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

m = import_pure("experiment_logger")
llm_contracts = import_pure("external_llm_contracts")


class ExperimentLoggerTests(unittest.TestCase):
    def test_preparation_audit_is_local_frozen_and_non_overwriting(self):
        profile = {"digest": "a" * 64, "values": {
            "schema": "llm_pda_personalization_context_v1",
            "profile_category_id": "category_A"}}
        scenario_prep = {"digest": "b" * 64, "values": {
            "schema": "llm_pda_scenario_preparation_v1", "scenario_digest": "c" * 64}}
        paths = []
        for _ in range(2):
            logger = m.ExperimentLogger()
            logger.start_trial(self._context(), self._scenario(), self._condition(),
                               "stage", personalization_context=profile,
                               scenario_preparation=scenario_prep)
            profile["values"]["profile_category_id"] = "category_B"
            result = logger.finalize("COMPLETE", "test", 1.0)
            paths.append(result["events_path"])
            payload = json.loads(paths[-1].read_text(encoding="utf-8"))
            self.assertEqual(payload["personalization_context"]["digest"], "a" * 64)
            self.assertEqual(payload["scenario_preparation"]["digest"], "b" * 64)
            self.assertEqual(tuple(logger.fieldnames), tuple(m.ExperimentLogger().fieldnames))
        self.assertNotEqual(paths[0], paths[1])
        self.assertEqual(json.loads(paths[0].read_text(encoding="utf-8"))
                         ["personalization_context"]["values"]["profile_category_id"], "category_A")

    def test_external_llm_event_is_typed_redacted_and_csv_compatible(self):
        logger = m.ExperimentLogger()
        original_fields = tuple(logger.fieldnames)
        logger.start_trial(self._context(), self._scenario(), self._condition(), "stage")
        logger.record_external_llm_event(llm_contracts.LLMEventRecord(
            "receive", 0.5, correlation_id="corr", epoch=2,
            source_fields=("sim.ego.v1.speed_mps",), request_bytes=100,
            response_bytes=50, latency_ms=25.0,
        ))
        logger.record_external_llm_event(llm_contracts.LLMEventRecord(
            "error", 0.6, correlation_id="corr", epoch=2,
            error_category="connector_exception",
        ))
        result = logger.finalize("COMPLETE", "test", 1.0)
        payload = json.loads(result["events_path"].read_text(encoding="utf-8"))
        event = next(item for item in payload["events"] if item["event_type"] == "external_llm_receive")
        self.assertEqual(event["details"]["correlation_id"], "corr")
        self.assertNotIn("request_body", json.dumps(event))
        self.assertTrue(any(
            item["event_type"] == "external_llm_error"
            and item["details"]["error_category"] == "connector_exception"
            for item in payload["events"]
        ))
        self.assertEqual(tuple(logger.fieldnames), original_fields)
        logger = m.ExperimentLogger()
        logger.start_trial(self._context(), self._scenario(), self._condition(), "stage")
        with self.assertRaises(ValueError):
            logger.record_external_llm_event({"response_body": "CANARY"})
        logger.finalize("ABORTED", "test", 0.0)
    def test_device_time_provenance_is_redacted_and_csv_compatible(self):
        logger = m.ExperimentLogger()
        original_fields = tuple(logger.fieldnames)
        logger.start_trial(self._context(), self._scenario(), self._condition(), "stage", device_bindings={"binding_id": "eye", "identity_hash": "a" * 64}, device_plan={"resolved_device_bindings": {"optional": None}})
        logger.record_device_time_event({
            "event_type": "sample", "binding_id": "eye", "reset_epoch": 0,
            "connection_epoch": 1, "source_timestamp_ns": 10,
            "host_receive_monotonic_ns": 20, "mapped_timestamp_ns": None,
            "mapping_revision": None, "mapping_uncertainty_ns": None,
            "mapping_valid": False, "simulation_time_ns": 30,
        })
        result = logger.finalize("COMPLETE", "test", 1.0)
        payload = json.loads(result["events_path"].read_text(encoding="utf-8"))
        self.assertEqual(tuple(logger.fieldnames), original_fields)
        self.assertEqual(payload["device_bindings"]["identity_hash"], "a" * 64)
        self.assertIsNone(payload["device_plan"]["resolved_device_bindings"]["optional"])
        self.assertEqual([item["event_type"] for item in payload["events"] if item["event_type"] == "sample"], ["sample"])
        logger = m.ExperimentLogger()
        with self.assertRaises(ValueError):
            logger.start_trial(self._context(), self._scenario(), self._condition(), "stage", device_bindings={"serial_number": "raw"})

    def setUp(self):
        self._temp_dir = tempfile.TemporaryDirectory()
        self.experiment_dir = Path(self._temp_dir.name)
        self._experiment_dir_patch = patch.object(
            m,
            "EXPERIMENT_DIR",
            self.experiment_dir,
        )
        self._experiment_dir_patch.start()

    def tearDown(self):
        self._experiment_dir_patch.stop()
        self._temp_dir.cleanup()

    @staticmethod
    def _context():
        return {
            "participant_id": "P001",
            "session_id": "S001",
            "condition_id": "condition-alpha",
            "trial_number": 1,
        }

    @staticmethod
    def _scenario():
        return {"scenario_name": "highway-test", "events": []}

    @staticmethod
    def _condition():
        return {
            "schema": "llm_pda_condition_v2",
            "condition_id": "condition-alpha",
            "decision": {"provider": "fixed", "personalize_delivery": False},
            "warning": {
                "enabled": True,
                "modalities": {
                    "visual": {"enabled": True, "message": "Take over"},
                    "auditory_tone": {"enabled": False},
                },
            },
            "factor_tags": {"delivery": "visual", "message": "fixed"},
        }

    def _run_trial(self, logger, condition):
        csv_path = logger.start_trial(
            self._context(),
            self._scenario(),
            condition,
            "omniverse://test/highway.usd",
        )
        result = logger.finalize("COMPLETE", "test", 1.0)
        return csv_path, result

    def test_start_trial_preserves_complete_condition_snapshot_and_separate_id(self):
        condition = self._condition()
        logger = m.ExperimentLogger()

        _, result = self._run_trial(logger, condition)

        with result["events_path"].open("r", encoding="utf-8") as stream:
            metadata = json.load(stream)
        self.assertEqual(condition, metadata["condition_snapshot"])
        self.assertEqual("condition-alpha", metadata["condition_id"])

    def test_start_trial_keeps_existing_non_overwrite_run_suffix_behavior(self):
        logger = m.ExperimentLogger()
        first_csv, first_result = self._run_trial(logger, self._condition())
        first_csv_contents = first_csv.read_bytes()
        first_events_contents = first_result["events_path"].read_bytes()

        second_csv, second_result = self._run_trial(logger, self._condition())

        self.assertEqual("trial_001_condition-alpha_highway-test.csv", first_csv.name)
        self.assertEqual(
            "trial_001_condition-alpha_highway-test_run02.csv",
            second_csv.name,
        )
        self.assertEqual(
            "trial_001_condition-alpha_highway-test_run02_events.json",
            second_result["events_path"].name,
        )
        self.assertEqual(first_csv_contents, first_csv.read_bytes())
        self.assertEqual(first_events_contents, first_result["events_path"].read_bytes())

    def test_control_authority_provenance_is_distinct_and_persisted(self):
        logger = m.ExperimentLogger()
        original_fields = tuple(logger.fieldnames)
        logger.start_trial(
            self._context(),
            self._scenario(),
            self._condition(),
            "omniverse://test/highway.usd",
            runtime_mode="VALIDATION",
        )
        facts = (
            "takeover_request_issued",
            "physical_input_detected",
            "authority_transition",
            "control_applied",
        )
        for sequence, fact in enumerate(facts, 1):
            logger.record_control_authority_provenance({
                "schema": "llm_pda_ego_control_provenance_v1",
                "sequence": sequence,
                "fact": fact,
                "runtime_mode": "VALIDATION",
                "source_id": "automation" if sequence != 2 else "keyboard-manual",
                "epoch": 3,
                "time_s": sequence / 10.0,
                "details": {"test": True},
            })
        result = logger.finalize("COMPLETE", "test", 1.0)
        payload = json.loads(result["events_path"].read_text(encoding="utf-8"))
        records = [item for item in payload["events"] if item["event_type"] in facts]
        self.assertEqual([item["event_type"] for item in records], list(facts))
        self.assertEqual(payload["runtime_mode"], "VALIDATION")
        self.assertTrue(
            all(item["details"]["runtime_mode"] == "VALIDATION" for item in records)
        )
        self.assertTrue(all(item["details"]["epoch"] == 3 for item in records))
        self.assertTrue(all("source_id" in item["details"] for item in records))
        self.assertTrue(all("time_s" in item["details"] for item in records))
        self.assertEqual(tuple(logger.fieldnames), original_fields)
        self.assertEqual(
            logger.fieldnames[21:29],
            [
                "control_accelerator",
                "control_brake0",
                "control_brake",
                "control_brake1",
                "control_handbrake",
                "control_steer",
                "control_steer_left",
                "control_steer_right",
            ],
        )


if __name__ == "__main__":
    unittest.main()
