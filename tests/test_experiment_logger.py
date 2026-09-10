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


class ExperimentLoggerTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
