import importlib.util,json,unittest
from pathlib import Path
from invalid_fixture import invalid_bundle
ROOT=Path(__file__).resolve().parents[6]
spec=importlib.util.spec_from_file_location('scenario_model',ROOT/'extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py');model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
class InvalidFixtureTests(unittest.TestCase):
    def test_copied_approved_input_stays_exact_and_invalid_lane_survives_normalization(self):
        scenario=json.loads((ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json').read_text());condition=json.loads((ROOT/'conditions/no_warning_control.json').read_text())
        approved={'id':'control','label':'No warning diagnostic','scenario':scenario,'condition':condition};before=json.dumps(approved,sort_keys=True)
        bad=invalid_bundle(approved)
        self.assertEqual(json.dumps(approved,sort_keys=True),before)
        self.assertEqual(bad['condition'],condition)
        self.assertEqual(model.normalize_scenario(bad['scenario'])['ego']['target_lane'],'PRIVATE_ERROR_CANARY')
        self.assertNotIn('PRIVATE_ERROR_CANARY',model.LANES)
        bad['scenario']['ego']['target_lane']=scenario['ego']['target_lane'];self.assertEqual(bad['scenario'],scenario)
    def test_empty_dict_is_supported_defaults_not_invalid(self):
        self.assertEqual(model.normalize_scenario({})['ego']['target_lane'],'center')
if __name__=='__main__':unittest.main(verbosity=2)
