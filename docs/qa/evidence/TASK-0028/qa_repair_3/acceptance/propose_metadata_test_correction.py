"""Produce review-only test/probe deltas. Never edit source or run tests."""
from pathlib import Path
import ast,difflib,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=Path('D:/ov/LLM-PDA-Simulator')
RUN=HERE/'desktop_smoke/20261003T205252614481Z-df960a199ff04880b6c0e0fbf2e13516'
LOGICAL='C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml'
CANONICAL='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2/config/extension.gen.toml'
BASELINE='1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618'
ORDERONLY='49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f'
assert hashlib.sha256((RUN/'shared_generated_before.toml').read_bytes()).hexdigest()==BASELINE
assert hashlib.sha256((RUN/'shared_generated_after.toml').read_bytes()).hexdigest()==ORDERONLY
helper=f'''
UIAPP_GENERATED_LOGICAL = {LOGICAL!r}
UIAPP_GENERATED_CANONICAL = {CANONICAL!r}
UIAPP_GENERATED_BASELINE_SHA = {BASELINE!r}
UIAPP_GENERATED_ORDERONLY_SHA = {ORDERONLY!r}

def _generated_uiapp_preserved(logical, canonical, expected_sha, actual_sha, alias_reparse):
    # Exact two preserved byte variants only. No semantic/global-cache exception.
    return (logical == UIAPP_GENERATED_LOGICAL and canonical == UIAPP_GENERATED_CANONICAL
            and expected_sha == UIAPP_GENERATED_BASELINE_SHA and alias_reparse is True
            and actual_sha in (UIAPP_GENERATED_BASELINE_SHA, UIAPP_GENERATED_ORDERONLY_SHA))

'''
source=(ROOT/'tests/test_kit1103_migration.py').read_text()
candidate=source.replace('class Kit1103MigrationTests',helper+'class Kit1103MigrationTests',1)
old="            if row['sha256']: self.assertEqual(sha(row['path']), row['sha256'])"
new="""            if row['sha256']:
                path = Path(row['path'])
                actual_sha = sha(path)
                if path.absolute().as_posix() == UIAPP_GENERATED_LOGICAL:
                    self.assertTrue(_generated_uiapp_preserved(
                        path.absolute().as_posix(), path.resolve().as_posix(), row['sha256'], actual_sha,
                        bool(getattr(path.parent.parent.lstat(), 'st_file_attributes', 0) & 0x400)), row['path'])
                else:
                    self.assertEqual(actual_sha, row['sha256'], row['path'])"""
assert source.count(old)==1
candidate=candidate.replace(old,new,1)
test='''    def test_shared_uiapp_generated_metadata_exact_variants_fail_closed(self):
        run = ROOT / 'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/desktop_smoke/20261003T205252614481Z-df960a199ff04880b6c0e0fbf2e13516'
        baseline = (run / 'shared_generated_before.toml').read_bytes()
        reordered = (run / 'shared_generated_after.toml').read_bytes()
        digest = lambda value: hashlib.sha256(value).hexdigest()
        self.assertEqual(digest(baseline), UIAPP_GENERATED_BASELINE_SHA)
        self.assertEqual(digest(reordered), UIAPP_GENERATED_ORDERONLY_SHA)
        base = [UIAPP_GENERATED_LOGICAL, UIAPP_GENERATED_CANONICAL, UIAPP_GENERATED_BASELINE_SHA,
                UIAPP_GENERATED_BASELINE_SHA, True]
        for variant in (baseline, reordered):
            facts = list(base); facts[3] = digest(variant)
            self.assertTrue(_generated_uiapp_preserved(*facts))
        for index, value in ((0, UIAPP_GENERATED_LOGICAL + '.other'),
                             (1, UIAPP_GENERATED_CANONICAL + '.other'),
                             (2, '0' * 64), (3, '0' * 64), (4, False), (4, 1)):
            facts = list(base); facts[index] = value
            self.assertFalse(_generated_uiapp_preserved(*facts), (index, value))
        mutations = {
            'member_changed': baseline.replace(b'698af100', b'ffffffff'),
            'member_removed': baseline.replace(b'            0 = "698af100"\\r\\n', b'').replace(b'            0 = "698af100"\\n', b''),
            'duplicate_member': baseline.replace(b'00c488ae', b'698af100'),
            'archive_changed': baseline.replace(b'9c47f1d908b37db2.zip', b'ffffffffffffffff.zip'),
            'other_field': baseline.replace(b'date = 1783848252', b'date = 1783848253'),
            'unknown_metadata': baseline + b'\\n[unknown]\\nvalue = true\\n',
        }
        for name, payload in mutations.items():
            self.assertNotEqual(payload, baseline, name)
            facts = list(base); facts[3] = digest(payload)
            self.assertFalse(_generated_uiapp_preserved(*facts), name)

'''
candidate=candidate.replace('    def test_routing_contract_startup_and_exact_readback(self):',test+'    def test_routing_contract_startup_and_exact_readback(self):',1)
ast.parse(candidate)
(HERE/'proposed_test_kit1103_migration.py').write_text(candidate)
(HERE/'proposed_test_kit1103_migration.diff').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='a/tests/test_kit1103_migration.py',tofile='b/tests/test_kit1103_migration.py')))
wrapper=(HERE/'run_desktop_smoke_r3.py').read_text()
proposed=wrapper.replace('def shared_profiles():',helper+'def shared_profiles():',1)
line="        rows.append({'path':str(path),'exists':path.exists(),'sha256':actual,'expected':prior['sha256'],'matches':path.exists()==prior['exists'] and actual==prior['sha256']})"
replacement="""        raw_matches = path.exists()==prior['exists'] and actual==prior['sha256']
        scope_valid = raw_matches
        if path.absolute().as_posix() == UIAPP_GENERATED_LOGICAL:
            scope_valid = path.is_file() and prior['exists'] is True and _generated_uiapp_preserved(
                path.absolute().as_posix(),path.resolve().as_posix(),prior['sha256'],actual,
                bool(getattr(path.parent.parent.lstat(),'st_file_attributes',0)&0x400))
        rows.append({'path':str(path),'exists':path.exists(),'sha256':actual,'expected':prior['sha256'],
                     'raw_matches':raw_matches,'scope_valid':scope_valid,'matches':scope_valid})"""
assert wrapper.count(line)==1
proposed=proposed.replace(line,replacement,1);ast.parse(proposed)
(HERE/'proposed_run_desktop_smoke.py').write_text(proposed)
(HERE/'proposed_run_desktop_smoke.diff').write_text(''.join(difflib.unified_diff(wrapper.splitlines(True),proposed.splitlines(True),fromfile='preserved/run_desktop_smoke_r3.py',tofile='proposed_run_desktop_smoke.py')))
(HERE/'metadata_assertion_proposal.json').write_text(json.dumps({'classification_proposed':'TEST_ERROR','source_mutation':False,'tests_or_native_executed':False,'required_original_test_remains':'test_meta_and_old_baseline_preservation','additive_test':'test_shared_uiapp_generated_metadata_exact_variants_fail_closed','logical':LOGICAL,'canonical':CANONICAL,'baseline_raw_sha256':BASELINE,'only_other_raw_sha256':ORDERONLY,'other22_rows':'exact exists/raw SHA unchanged','raw_fail_preserved':True,'payload_prior_coverage':'extension.toml exists in23-row raw authority/backup; license full prior bytes NOT_CAPTURED','retrospective_junction_identity':'Current canonical/attributes observed; prior full birth/inode snapshot NOT_CAPTURED. Prospective exact endpoint/reparse guard required. No original raw failure relabeled.','source_test_diff_sha256':hashlib.sha256((HERE/'proposed_test_kit1103_migration.diff').read_bytes()).hexdigest(),'wrapper_diff_sha256':hashlib.sha256((HERE/'proposed_run_desktop_smoke.diff').read_bytes()).hexdigest(),'project_cycle_cost':0},indent=2))
