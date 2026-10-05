"""Frozen migration identities and pure native doubles; never runtime QA evidence."""
from __future__ import annotations

import ast
import asyncio
import copy
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import subprocess
import tomllib
import types
import unittest
from unittest.mock import patch

from tools import launch_kit1103 as migration, launch_meta_xr_simulator as meta, launch_simulator

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'apps/kit1103'
RUNTIME = Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
ANCESTOR_AUTHORITY = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/migration_authority.json'
ANCESTOR_AUTHORITY_SHA = '8afe1ad9f3dab771bb0277db3e9596575f3ef82b0803ccda0234deff84c78d5d'
ANCESTOR_RESOLUTION_SHA = '8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0'
AUTHORITY = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/migration_authority.json'
AUTHORITY_SHA = '8f46e6a433aacae3cceef2adc234a0034a64356fd7bcc8a016953b8850ecd03c'
RESOLUTION_SHA = '58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f'
ROUTING = '/app/hydra/renderSettings/saveUsdAttributes'
spec = importlib.util.spec_from_file_location('_task28_migration_meta_test_helpers', ROOT / 'tests/test_meta_xr_simulator.py')
meta_helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(meta_helpers)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


UIAPP_GENERATED_LOGICAL = 'C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml'
UIAPP_GENERATED_CANONICAL = 'C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2/config/extension.gen.toml'
UIAPP_GENERATED_BASELINE_SHA = '1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618'
UIAPP_GENERATED_ORDERONLY_SHA = '49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f'

def _generated_uiapp_preserved(logical, canonical, expected_sha, actual_sha, alias_reparse):
    # Exact two preserved byte variants only. No semantic/global-cache exception.
    return (logical == UIAPP_GENERATED_LOGICAL and canonical == UIAPP_GENERATED_CANONICAL
            and expected_sha == UIAPP_GENERATED_BASELINE_SHA and alias_reparse is True
            and actual_sha in (UIAPP_GENERATED_BASELINE_SHA, UIAPP_GENERATED_ORDERONLY_SHA))

class Kit1103MigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if sha(AUTHORITY) != AUTHORITY_SHA:
            raise AssertionError('Independent root migration authority changed')
        cls.authority = json.loads(AUTHORITY.read_text())
        if sha(ANCESTOR_AUTHORITY) != ANCESTOR_AUTHORITY_SHA:
            raise AssertionError('Independent ancestor authority changed')
        cls.ancestor_authority = json.loads(ANCESTOR_AUTHORITY.read_text())
        ancestor = ROOT / cls.ancestor_authority['resolution_receipt_path']
        if sha(ancestor) != ANCESTOR_RESOLUTION_SHA:
            raise AssertionError('Original complete graph receipt changed')
        cls.ancestor_resolution = json.loads(ancestor.read_text())
        extra = AUTHORITY.parent / 'meta_profile_entry_authority.json'
        if sha(extra) != 'f80744e1f4b0fe3475b4a3d6d3db087c894fc7a2311e3a0359c4756c19a60eb9':
            raise AssertionError('Independent Meta profile entry authority changed')
        path = ROOT / cls.authority['resolution_receipt_path']
        if sha(path) != RESOLUTION_SHA:
            raise AssertionError('Independent complete graph receipt changed')
        cls.resolution = json.loads(path.read_text())
        cls.receipt = migration.load_provenance()
        admission = AUTHORITY.parent / 'profile_admission_authority.json'
        if sha(admission) != 'c565b3048f06b9a355129b53d4f14ca7fdbed72dbc20078971a0f255dff5bd57':
            raise AssertionError('Independent profile admission authority changed')
        cls.profile_authority = json.loads(admission.read_text())
        if sha(migration.DEFAULT_RECEIPT) != '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151':
            raise AssertionError('Approved exact supplemental provenance changed')

    def test_receipt_pins_target_commit_kernel_and_dependency_set(self):
        r, a = self.receipt, self.authority
        for key in ('template_commit', 'kit_build', 'kernel_archive_sha256', 'python_version', 'platform', 'python_abi'):
            self.assertEqual(r[key], self.ancestor_authority[key], key)
            if key in a: self.assertEqual(r[key], a[key], key)
        self.assertEqual(r['resolution_receipt_sha256'], RESOLUTION_SHA)
        self.assertEqual(r['ancestor_resolution_receipt_sha256'], ANCESTOR_RESOLUTION_SHA)
        ancestor_provenance = ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_b3/ancestor_application_provenance.json'
        self.assertEqual(sha(ancestor_provenance), '0b5af1af0f31a78b671e1682af0ebf64a9226424a706aca3e4d3ccb0778e115e')
        self.assertEqual(r['ancestor_provenance_sha256'], sha(ancestor_provenance))
        self.assertEqual(r['resolved_packages'], self.resolution['new_complete_resolved_cache'])
        self.assertEqual(len(r['resolved_packages']), a['resolved_package_count'])
        self.assertEqual(a['resolved_package_count'], 214)
        self.assertEqual(sum(len(p['files']) for p in r['resolved_packages']), 20410)
        self.assertEqual(len(self.ancestor_resolution['new_complete_resolved_cache']), 204)
        self.assertEqual(sum(len(p['files']) for p in self.ancestor_resolution['new_complete_resolved_cache']), 18236)
        self.assertEqual(self.resolution['added_ids'], a['added_package_ids'])
        self.assertEqual(self.resolution['removed_ids'], [])
        self.assertEqual(self.resolution['replaced_ids'], [])
        self.assertEqual(len(r['kernel_members']), 4959)
        self.assertEqual({p['id'] for p in r['resolved_packages']},
                         {p['id'] for p in self.resolution['new_complete_resolved_cache']})
        self.assertEqual(migration.validate_receipt(RUNTIME), r)
        peers = {p['id'] for p in r['resolved_packages']}
        for name in ('omni.physx', 'omni.physx.cooking', 'omni.physx.foundation', 'omni.physx.gpu',
                     'omni.physx.stageupdate', 'omni.usd.schema.physx', 'omni.usdphysics'):
            self.assertIn(name + '-110.3.2+110.3.0.wx64.r.cp312.u7f4', peers)
        self.assertIn('omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312', peers)
        self.assertIn('omni.kit.xr.system.openxr-109.1.0+00c488ae.wx64.r.cp312', peers)

    def test_migration_app_only_allowed_identity_and_lock_delta(self):
        for entry, approved in zip(self.receipt['apps'], self.authority['resolved_apps']):
            original = tomllib.loads((ROOT / entry['source_path']).read_text())
            actual = tomllib.loads((ROOT / entry['path']).read_text())
            expected = copy.deepcopy(original)
            expected['package']['version'] = '0.1.1'
            expected.setdefault('settings', {}).setdefault('app', {}).setdefault('exts', {})['enabled'] = approved['generated_lock']
            if entry['path'].endswith('.xr.kit'):
                expected['dependencies']['llmpda.sim']['version'] = '=0.1.1'
                expected['settings']['app']['hydra'] = {'renderSettings': {'saveUsdAttributes': False}}
                self.assertIs(actual['settings']['app']['hydra']['renderSettings']['saveUsdAttributes'], False)
                raw = (ROOT / entry['path']).read_bytes()
                addition = b'\n[settings.app.hydra.renderSettings]\nsaveUsdAttributes = false\n'
                self.assertEqual(raw.replace(b'\r\n', b'\n').count(addition), 1)
                self.assertEqual(sha(ROOT / entry['path']), approved['post_resolution_sha256'])
            else:
                expected['dependencies']['omni.physx.vehicle'] = self.authority['vehicle_dependency']
                self.assertEqual(sha(ROOT / entry['path']), approved['post_resolution_sha256'])
                self.assertNotIn('hydra', actual['settings']['app'])
            self.assertEqual(actual, expected)
            old = next(e for e in self.ancestor_authority['resolved_apps'] if Path(e['source']).name == Path(entry['source_path']).name)
            self.assertEqual(sha(ROOT / entry['source_path']), old['source_sha256'])
            self.assertEqual(sha(ROOT / entry['path']), entry['sha256'])

    def test_migration_command_only_two_approved_path_substitutions(self):
        with patch.object(migration, 'validate_receipt', return_value=self.receipt):
            for mode in ('desktop', 'xr'):
                before = launch_simulator.build_command(RUNTIME, mode)
                after = migration.build_command(RUNTIME, mode)
                changes = [i for i in range(len(before)) if before[i] != after[i]]
                self.assertEqual(changes, [1, before.index(str(ROOT / 'apps'))])
                self.assertEqual(after[1], str(APP / launch_simulator.APP_FILES[mode]))
                self.assertEqual(after[changes[1]], str(APP))
                self.assertNotIn(str(ROOT / 'apps'), after)
                self.assertEqual(after[len(before) - 3:len(before)], before[-3:])
                tail = ['--portable-root', str(migration.PORTABLE_ROOT)]
                if mode == 'desktop': tail.append('--/app/hydra/renderSettings/saveUsdAttributes=false')
                self.assertEqual(after[len(before):], tail)
                self.assertEqual(len(after), len(before) + len(tail))
                self.assertNotIn('llmpda.xr.streaming', after)
                self.assertFalse(any('renderer' in arg or 'ecoMode' in arg for arg in after))
            with patch.object(meta.subprocess, 'Popen', side_effect=AssertionError('No dry-run process')):
                with patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertEqual(migration.main(['--kit-root', str(RUNTIME), '--dry-run']), 0)
                    self.assertEqual(json.loads(output.getvalue())['environment_overrides'], {'OMNICLIENT_HUB_MODE': 'disabled'})
                with patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertEqual(meta.main(['--kit-root', str(RUNTIME), '--migration-receipt',
                                               str(migration.DEFAULT_RECEIPT), '--dry-run']), 0)
                    command = json.loads(output.getvalue())['argv']
                    self.assertEqual(command[:len(after)], migration.build_command(RUNTIME, 'xr'))
                    self.assertEqual(command.count('--/xr/persistence/enabled=false'), 1)
                    self.assertNotIn(str(ROOT / 'apps'), command)
        legacy = meta.build_command(Path('legacy'), meta_helpers.MANIFEST)
        base = launch_simulator.build_command(Path('legacy'), 'xr')
        self.assertEqual(legacy[:len(base)], base)

    def _before_desktop_routing_command(self, mode):
        before = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_4_20261004/before_source/tools/launch_kit1103.py'
        self.assertEqual(sha(before), 'c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb')
        function = next(n for n in ast.parse(before.read_text()).body
                        if isinstance(n, ast.FunctionDef) and n.name == 'build_command')
        namespace = dict(Path=Path, ROOT=ROOT, DEFAULT_RECEIPT=migration.DEFAULT_RECEIPT,
                         PORTABLE_ROOT=migration.PORTABLE_ROOT, launch_simulator=launch_simulator,
                         validate_receipt=lambda *a, **k: self.receipt, validate_profile=lambda: None)
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(before), 'exec'), namespace)
        return namespace['build_command'](RUNTIME, mode)

    def test_desktop_migration_routes_render_opinions_at_startup(self):
        flag = '--/app/hydra/renderSettings/saveUsdAttributes=false'
        with patch.object(migration, 'validate_receipt', return_value=self.receipt):
            expected = self._before_desktop_routing_command('desktop') + [flag]
            self.assertEqual(migration.build_command(RUNTIME, 'desktop'), expected)
            self.assertEqual(expected.count(flag), 1)
            with patch.object(migration, 'prepare_profile') as prepare, patch.object(migration.subprocess, 'Popen') as popen:
                with patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertEqual(migration.main(['--kit-root', str(RUNTIME), '--mode', 'desktop', '--dry-run']), 0)
                self.assertEqual(json.loads(output.getvalue())['argv'], expected)
                prepare.assert_not_called(); popen.assert_not_called()

    def test_desktop_routing_does_not_change_original_or_xr_launch(self):
        inputs = self.receipt['source_inputs'] + self.receipt['apps']
        hashes = {str(ROOT / e['path']): sha(ROOT / e['path']) for e in inputs}
        hashes[str(migration.DEFAULT_RECEIPT)] = sha(migration.DEFAULT_RECEIPT)
        parent = dict(migration.os.environ)
        with patch.object(migration, 'validate_receipt', return_value=self.receipt):
            self.assertEqual(migration.build_command(RUNTIME, 'xr'), self._before_desktop_routing_command('xr'))
            for mode in ('desktop', 'xr'):
                command = launch_simulator.build_command(RUNTIME, mode)
                self.assertNotIn('--/app/hydra/renderSettings/saveUsdAttributes=false', command)
                self.assertEqual(command, launch_simulator.build_command(RUNTIME, mode))
        self.assertEqual(dict(migration.os.environ), parent)
        self.assertEqual({p: sha(p) for p in hashes}, hashes)
        for entry in inputs: self.assertEqual(sha(ROOT / entry['path']), entry['sha256'])

    def test_desktop_routing_override_is_unique_and_nonpersistent(self):
        flag = '--/app/hydra/renderSettings/saveUsdAttributes=false'
        marker = migration.PORTABLE_ROOT / migration.PROFILE_MARKER
        before = marker.read_bytes()
        with patch.object(migration, 'validate_receipt', return_value=self.receipt):
            command = migration.build_command(RUNTIME, 'desktop')
            self.assertEqual(command, migration.build_command(RUNTIME, 'desktop'))
            self.assertEqual(command, self._before_desktop_routing_command('desktop') + [flag])
            self.assertEqual(command.count(flag), 1)
            self.assertFalse(any(arg.startswith('--/persistent/') or 'settings/persistent' in arg
                                 or 'resetUser' in arg or 'loadUserConfig' in arg for arg in command))
            with self.assertRaises(ValueError): migration.build_command(RUNTIME, 'unsupported')
        self.assertEqual(marker.read_bytes(), before)

    def test_wrong_runtime_or_incomplete_receipt_fails_closed(self):
        for root in (Path('D:/ov/kit-app-template/_build/windows-x86_64/release'), Path('missing-release')):
            with self.assertRaisesRegex(ValueError, 'no legacy fallback'):
                migration.build_command(root)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'receipt.json'
            for raw in (b'{}', b'{broken', b'[]', json.dumps({**self.receipt, 'platform': 'linux-x86_64'}).encode()):
                path.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, 'pinned candidate'):
                    migration.build_command(RUNTIME, receipt=path)
        real_hash = migration.file_sha256
        for entry in self.receipt['source_inputs'] + self.receipt['meta_files']:
            damaged = Path(entry['path'])
            if not damaged.is_absolute(): damaged = ROOT / damaged
            def changed(path, damaged=damaged):
                return '0' * 64 if Path(path).resolve() == damaged.resolve() else real_hash(path)
            with patch.object(migration, 'file_sha256', side_effect=changed):
                with self.assertRaisesRegex(ValueError, 'input changed'):
                    migration.validate_receipt(RUNTIME)
        for filename in ('tools/launch_kit1103.py', 'tools/launch_meta_xr_simulator.py'):
            calls = {n.attr for n in ast.walk(ast.parse((ROOT / filename).read_text())) if isinstance(n, ast.Attribute)}
            self.assertFalse({'kill', 'terminate', 'system', 'run'} & calls)

    def test_meta_and_old_baseline_preservation(self):
        # Independent root snapshot raw digest is read before any candidate data.
        a = self.ancestor_authority
        prior = ROOT / a['prior_evidence_snapshot_path']
        self.assertEqual(sha(prior), a['prior_evidence_snapshot_sha256'])
        evidence = json.loads(prior.read_text())['prior_evidence']
        self.assertEqual(len(evidence), 230)
        for row in evidence:
            self.assertEqual(sha(row['path']), row['sha256'], row['path'])
        meta_helpers.MetaXRSimulatorTests.test_task2_entry_preservation(self)
        before = json.loads((ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/preservation_before.json').read_text())
        self.assertEqual(len(before['old_rows']), 331)
        for row in before['old_rows']:
            self.assertEqual(sha(row['path']), row['sha256'], row['path'])
        old = Path(before['old_checkout']) / '_build/windows-x86_64/release/kit'
        self.assertEqual(old.resolve(), Path(before['old_runtime_target']))
        for entry in self.receipt['meta_files']:
            self.assertEqual(sha(entry['path']), entry['sha256'])
        self.assertEqual(sha(ROOT / 'tools/launch_simulator.py'), next(e['sha256'] for e in self.receipt['source_inputs'] if e['path'] == 'tools/launch_simulator.py'))
        # Owner override1 initial-view correction: preserve B3 history and pin current source.
        historical_adapter = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_1_20261003/orchestrator/before_initial_view/app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
        self.assertEqual(sha(historical_adapter), self.authority['unchanged_adapter_sha256'])
        # Owner additional cycle2: preserve prior adapter and pin the approved scale correction.
        prior_scale_adapter = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_2_20261003/before_source/app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
        self.assertEqual(sha(prior_scale_adapter), 'c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea')
        # Owner additional cycle3: preserve the scale candidate and pin the moving ego anchor.
        prior_anchor_adapter = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_3_20261003/before_source/app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
        self.assertEqual(sha(prior_anchor_adapter), 'efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5')
        self.assertEqual(sha(meta_helpers.SOURCE), '9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c')
        checkpoint = ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_b/source_checkpoint.json'
        self.assertEqual(sha(checkpoint), self.authority['prior_candidate_checkpoint_sha256'])
        profiles = json.loads((ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a3/before.json').read_text())['profiles']
        for row in profiles:
            self.assertEqual(Path(row['path']).exists(), row['exists'])
            if row['sha256']:
                path = Path(row['path'])
                actual_sha = sha(path)
                if path.absolute().as_posix() == UIAPP_GENERATED_LOGICAL:
                    self.assertTrue(_generated_uiapp_preserved(
                        path.absolute().as_posix(), path.resolve().as_posix(), row['sha256'], actual_sha,
                        bool(getattr(path.parent.parent.lstat(), 'st_file_attributes', 0) & 0x400)), row['path'])
                else:
                    self.assertEqual(actual_sha, row['sha256'], row['path'])

    def test_shared_uiapp_generated_metadata_exact_variants_fail_closed(self):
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
            'member_removed': baseline.replace(b'            0 = "698af100"\r\n', b'').replace(b'            0 = "698af100"\n', b''),
            'duplicate_member': baseline.replace(b'00c488ae', b'698af100'),
            'archive_changed': baseline.replace(b'9c47f1d908b37db2.zip', b'ffffffffffffffff.zip'),
            'other_field': baseline.replace(b'date = 1783848252', b'date = 1783848253'),
            'unknown_metadata': baseline + b'\n[unknown]\nvalue = true\n',
        }
        for name, payload in mutations.items():
            self.assertNotEqual(payload, baseline, name)
            facts = list(base); facts[3] = digest(payload)
            self.assertFalse(_generated_uiapp_preserved(*facts), name)

    def test_routing_contract_startup_and_exact_readback(self):
        self.assertEqual(self.receipt['routing_setting'], ROUTING)
        self.assertIs(self.receipt['xr_routing_value'], False)
        for wrong in (None, True, 0, 1, 'False', '', [], {}):
            h = meta_helpers.Harness()
            h.settings.values[ROUTING] = wrong
            with h.loaded() as extension:
                with self.assertRaisesRegex(RuntimeError, 'exactly False'):
                    extension.MetaSimulatorExtension().on_startup('bad routing')
                self.assertEqual((h.core_acquisitions, h.settings_acquisitions), (0, 0))
                self.assertEqual(h.subscriptions, [])
                self.assertFalse(any(v.startswith('set:') for v in h.order))
                self.assertIsNone(extension.get_active_instance())
        source = meta_helpers.SOURCE.read_text()
        attrs = {n.attr for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Attribute)}
        self.assertFalse({'SetEditTarget', 'EditContext', 'SetPermissionToEdit', 'Set', 'Save', 'Export',
                          'RemovePrim', 'RemoveProperty', 'apply_rtx_schemas'} & attrs)

    def test_routing_process_scope_disable_and_desktop_after(self):
        async def run():
            h = meta_helpers.Harness()
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup('process scope')
                h.activate_output(instance)
                self.assertEqual(len(instance.get_status()['owned_settings']), 19)
                self.assertNotIn(ROUTING, instance.get_status()['owned_settings'])
                await instance.stop_viewing()
                self.assertIs(h.settings.get(ROUTING), False)
                h.updates = 0; h.activate_output(instance)
                self.assertEqual(instance.get_status()['calibration_count'], 2)
                h.settings.values[ROUTING] = True  # External actor: stop, never write it back.
                instance._on_update(None)
                self.assertTrue(instance.get_status()['runtime_error'])
                pending = instance._stop_task
                self.assertIsNotNone(pending)
                await pending
                self.assertIs(h.settings.get(ROUTING), True)
                self.assertFalse(any(event == 'set:' + ROUTING for event in h.order))
                with self.assertRaisesRegex(RuntimeError, 'exactly False'): instance.start_viewing()
                instance.on_shutdown()
                self.assertIsNone(extension.get_active_instance())
                self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
        asyncio.run(run())
        parent = {'XR_RUNTIME_JSON': 'prior', 'OMNICLIENT_HUB_MODE': 'prior'}
        before = dict(parent)
        meta.build_child_environment(Path('D:/MetaXR/meta_openxr_simulator.json'), parent)
        self.assertEqual(parent, before)
        desktop = tomllib.loads((APP / 'llmpda.sim.kit').read_text())
        self.assertNotIn('hydra', desktop['settings']['app'])
        schema = next(p for p in self.receipt['resolved_packages'] if p['id'] == 'omni.usd.schema.render_settings.rtx-1.0.3+00c488ae')
        self.assertIs(tomllib.loads((Path(schema['target']) / 'config/extension.toml').read_text())['settings']['app']['hydra']['renderSettings']['saveUsdAttributes'], True)
        # Direct app/schema defaults stay True; the migration desktop CLI supplies process False.
        # These configuration assertions are not a native desktop-after run.

    def test_adapter_rejects_wrong_runtime_schema_or_routing_before_native_acquisition(self):
        cases = ('build', 'legacy', 'hash', 'platform', 'abi', 'python', 'schema', 'viewport', 'xr', 'openxr', 'path', 'missing', 'getter')
        for case in cases:
            h = meta_helpers.Harness()
            if case == 'build': h.kit_version = '110.3.0+feature.371400.00c488ae.gl'
            elif case == 'legacy': h.kit_version = '110.2.0+feature.342835.698af100.gl'
            elif case == 'hash': h.kit_hash = '698af100'
            elif case == 'platform': h.runtime_identity = ('linux', 8, (3, 12, 13))
            elif case == 'abi': h.runtime_identity = ('win32', 4, (3, 12, 13))
            elif case == 'python': h.runtime_identity = ('win32', 8, (3, 13, 0))
            elif case == 'getter': del h.app.get_kit_version
            else:
                name = {'schema': 'omni.usd.schema.render_settings.rtx', 'viewport': 'omni.kit.viewport.utility',
                        'xr': 'omni.kit.xr.core', 'openxr': 'omni.kit.xr.system.openxr'}.get(case, 'omni.usd.schema.render_settings.rtx')
                package = h.peer_ids[name]
                if case == 'path': h.peer_paths[package] = str(ROOT / 'wrong-package')
                elif case == 'missing': h.peer_ids[name] = None
                else: h.peer_dicts[package]['package/packageId'] = package.replace('00c488ae', '698af100')
            with h.loaded() as extension:
                with self.assertRaises((RuntimeError, AttributeError)):
                    extension.MetaSimulatorExtension().on_startup(case)
                self.assertEqual((h.core_acquisitions, h.settings_acquisitions, h.profile_acquisitions), (0, 0, 0), case)
                self.assertEqual(h.subscriptions, [], case)
                self.assertEqual(h.core.enables, 0, case)
                self.assertFalse(any(v.startswith('set:') for v in h.order), case)
                self.assertIsNone(extension.get_active_instance(), case)
        async def changed_peer():
            h = meta_helpers.Harness()
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup('live identity')
                h.activate_output(instance)
                h.kit_hash = 'changed'
                instance._on_update(None)
                self.assertTrue(instance._stopping)
                await instance._stop_task
                self.assertEqual(instance._owned, {})
                self.assertIs(h.settings.get(ROUTING), False)
                instance.on_shutdown()
        asyncio.run(changed_peer())

    def test_portable_profile_identity_and_child_environment_isolation(self):
        self.assertEqual(migration.PORTABLE_ROOT.as_posix(), self.authority['portable_root'])
        self.assertEqual(self.receipt['portable_root'], self.authority['portable_root'])
        parent = {'OMNICLIENT_HUB_MODE': 'owner-sentinel', 'XR_RUNTIME_JSON': 'owner-runtime', 'OTHER': 'retained'}
        before = dict(parent)
        child = migration.build_child_environment(parent)
        self.assertEqual(parent, before)
        self.assertEqual(child, {**before, 'OMNICLIENT_HUB_MODE': 'disabled'})
        self.assertIsNot(child, parent)
        with patch.object(migration, 'validate_receipt', return_value=self.receipt):
            for mode in ('desktop', 'xr'):
                first = migration.build_command(RUNTIME, mode)
                self.assertEqual(first, migration.build_command(RUNTIME, mode))
                tail = ['--portable-root', str(migration.PORTABLE_ROOT)]
                if mode == 'desktop': tail.append('--/app/hydra/renderSettings/saveUsdAttributes=false')
                self.assertEqual(first[-len(tail):], tail)
                self.assertFalse(any('reset' in arg or 'loadUserConfig' in arg or 'settings/persistent' in arg for arg in first))
            with patch.object(migration, 'prepare_profile', side_effect=AssertionError('Dry-run must not prepare profile')):
                with patch.object(migration.subprocess, 'Popen', side_effect=AssertionError('Dry-run must not launch')):
                    with patch('sys.stdout', new_callable=io.StringIO):
                        self.assertEqual(migration.main(['--kit-root', str(RUNTIME), '--dry-run']), 0)
                        self.assertEqual(meta.main(['--kit-root', str(RUNTIME), '--migration-receipt',
                                                   str(migration.DEFAULT_RECEIPT), '--dry-run']), 0)
        for bad in ('relative-profile', 'D:/outside/task3-1103', str(migration.PORTABLE_ROOT.parent / 'other'),
                    str(migration.PORTABLE_ROOT / '..' / 'task3-1103')):
            with self.assertRaises(ValueError): migration.validate_profile(bad)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / '_profiles/task3-1103'
            old_profile = Path(directory) / 'old.config'; old_profile.write_bytes(b'owner data')
            with patch.object(migration, 'PORTABLE_ROOT', path), patch.object(migration, '_profile_registry_policy', return_value=self.profile_authority['supplemental_package_policy']):
                self.assertEqual(migration.validate_profile(path), path)
                self.assertFalse(path.exists())
                self.assertEqual(migration.prepare_profile(path), path)
                self.assertEqual((path / migration.PROFILE_MARKER).read_bytes(), migration.PROFILE_MARKER_BYTES)
                self.assertEqual(migration.prepare_profile(path), path)
                marker = path / migration.PROFILE_MARKER
                marker.write_bytes(b'unowned')
                with self.assertRaisesRegex(ValueError, 'ownership'): migration.validate_profile(path)
                marker.write_bytes(migration.PROFILE_MARKER_BYTES)
                nested = path / 'foreign'; nested.mkdir()
                real_lstat = Path.lstat
                def native_junction(p, *args, **kwargs):
                    return types.SimpleNamespace(st_file_attributes=0x410) if p == nested else real_lstat(p, *args, **kwargs)
                with patch.object(Path, 'is_symlink', return_value=False), patch.object(Path, 'lstat', native_junction):
                    with self.assertRaisesRegex(ValueError, 'reparse'): migration.validate_profile(path)
                self.assertEqual(old_profile.read_bytes(), b'owner data')
            unowned = Path(directory) / 'unowned'; unowned.mkdir()
            with patch.object(migration, 'PORTABLE_ROOT', unowned), patch.object(migration, '_profile_registry_policy', return_value=self.profile_authority['supplemental_package_policy']):
                with self.assertRaisesRegex(ValueError, 'ownership'): migration.prepare_profile(unowned)
                self.assertEqual(list(unowned.iterdir()), [])
        # Both actual entry paths provision only after dry-run admission and before Popen.
        events, captured = [], []
        def popen(argv, **kwargs):
            events.append('popen'); captured.append((argv, kwargs))
            return types.SimpleNamespace(pid=123, wait=lambda: 7)
        with patch.object(migration, 'validate_receipt', return_value=self.receipt), \
             patch.object(migration, 'prepare_profile', side_effect=lambda: events.append('prepare')), \
             patch.object(migration.subprocess, 'Popen', side_effect=popen), \
             patch.dict(migration.os.environ, parent, clear=True):
            self.assertEqual(migration.main(['--kit-root', str(RUNTIME)]), 7)
            self.assertEqual(events, ['prepare', 'popen'])
            self.assertEqual(captured[-1][1]['env'], child)
            events.clear()
            self.assertEqual(meta.main(['--kit-root', str(RUNTIME), '--migration-receipt', str(migration.DEFAULT_RECEIPT)]), 7)
            self.assertEqual(events, ['prepare', 'popen'])
            self.assertEqual(captured[-1][1]['env'], {**child, 'XR_RUNTIME_JSON': str(meta.DEFAULT_RUNTIME_MANIFEST.resolve())})
            events.clear()
            self.assertEqual(meta.main(['--kit-root', str(RUNTIME)]), 7)
            self.assertEqual(events, ['popen'])
            self.assertNotIn('--portable-root', captured[-1][0])
        with patch.object(migration, 'prepare_profile'), patch.object(migration.subprocess, 'Popen') as spawn:
            spawn.return_value.pid = 42
            spawn.return_value.wait.side_effect = KeyboardInterrupt
            with patch('sys.stderr', new_callable=io.StringIO): self.assertEqual(migration.launch(['kit']), 130)
            spawn.return_value.terminate.assert_not_called()
            spawn.return_value.kill.assert_not_called()

    def test_vehicle_dependency_and_enabled_graph_are_coherent(self):
        vehicle_id = self.authority['vehicle_package_id']
        packages = {p['id']: p for p in self.receipt['resolved_packages']}
        vehicle = packages[vehicle_id]
        self.assertEqual(vehicle_id, 'omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4')
        self.assertIn('omni.physx.vehicle', self.receipt['runtime_peers'])
        desktop = tomllib.loads((APP / 'llmpda.sim.kit').read_text())
        self.assertEqual(desktop['dependencies']['omni.physx.vehicle'], {'version': '110.3.2', 'exact': True})
        for name in ('omni.physx', 'omni.kit.property.physics', 'omni.physx.demos', 'omni.physx.ui'):
            self.assertEqual(vehicle['dependencies'][name], {'version': '110.3.2', 'exact': True})
            peer = next(p for p in packages.values() if p['id'].startswith(name + '-'))
            self.assertTrue(peer['id'].startswith(name + '-110.3.2+110.3.0.'))
            self.assertIn('cp312.u7f4', peer['id'])
            self.assertEqual(sha(Path(peer['target']) / 'config/extension.toml'), peer['config_sha256'])
        self.assertFalse(any(p.startswith('omni.physx.vehicle-110.1.1') for p in packages))
        ancestor_ids = {p['id'] for p in self.ancestor_resolution['new_complete_resolved_cache']}
        self.assertEqual(set(packages) - ancestor_ids, set(self.authority['added_package_ids']))
        for fault in ('missing', 'old', 'path', 'config'):
            h = meta_helpers.Harness()
            if fault == 'missing': h.peer_ids['omni.physx.vehicle'] = None
            elif fault == 'old': h.peer_dicts[vehicle_id]['package/packageId'] = vehicle_id.replace('110.3.2', '110.1.1')
            elif fault == 'path': h.peer_paths[vehicle_id] = str(ROOT / 'wrong-vehicle')
            with h.loaded() as extension:
                contract = extension.load_migration()
                real = contract.file_sha256
                def altered(path):
                    return '0' * 64 if Path(path).resolve() == (Path(vehicle['target']) / 'config/extension.toml').resolve() else real(path)
                with patch.object(extension, 'load_migration', return_value=contract):
                    with patch.object(contract, 'file_sha256', side_effect=altered if fault == 'config' else real):
                        with self.assertRaises((RuntimeError, ValueError)):
                            extension.MetaSimulatorExtension().on_startup('bad vehicle')
                self.assertEqual((h.core_acquisitions, h.settings_acquisitions, h.profile_acquisitions), (0, 0, 0))
                self.assertEqual(h.subscriptions, [])
                self.assertEqual(h.core.enables, 0)
                self.assertIsNone(extension.get_active_instance())

    @contextlib.contextmanager
    def _profile_junction_fixture(self, modes):
        # Real Windows temp junctions; canonical package is only read, never changed.
        policy = self.profile_authority['supplemental_package_policy']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve() / 'profile'
            root.mkdir(); (root / migration.PROFILE_MARKER).write_bytes(migration.PROFILE_MARKER_BYTES)
            mounts = []
            try:
                for index in modes:
                    alias = root / policy['allowed_relative_paths'][index]
                    alias.parent.mkdir(parents=True, exist_ok=True)
                    result = subprocess.run(['cmd.exe', '/d', '/c', 'mklink', '/J', str(alias), str(Path(policy['canonical_target']))],
                                            capture_output=True, text=True, timeout=15)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    mounts.append(alias)
                with patch.object(migration, 'PORTABLE_ROOT', root), \
                     patch.object(migration, '_profile_registry_policy', return_value=policy):
                    yield root, mounts
            finally:
                for alias in mounts:
                    self.assertTrue(alias.absolute().is_relative_to(Path(directory).resolve()))
                    alias.rmdir()  # Remove only the temporary junction, never target payload.
                self.assertEqual(root.resolve(), Path(directory).resolve() / 'profile')
                self.assertFalse(root.lstat().st_file_attributes & 0x400)

    def test_profile_accepts_only_pinned_uiapp_registry_junctions(self):
        policy = self.profile_authority['supplemental_package_policy']
        self.assertEqual(self.receipt['profile_registry_packages'], [policy])
        before = json.loads((ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/profile_registry_correction/before_application_provenance.json').read_text())
        candidate = copy.deepcopy(self.receipt); candidate.pop('profile_registry_packages')
        self.assertEqual(candidate, before)  # Complete graph/locks/settings retained.
        actual = migration.inspect_profile()
        self.assertEqual(actual['mode'], 'owned')
        observed = next(p for p in actual['registry_packages'] if p['relative_path'] == policy['allowed_relative_paths'][0])
        self.assertEqual(observed['mode'], 'junction')
        self.assertEqual(observed['target'], policy['canonical_target'])
        self.assertEqual(observed['reparse_tag'], 2684354563)
        self.assertEqual(sha(migration.DEFAULT_RECEIPT), self.profile_authority['approved_provenance_sha256'])
        for modes in ((), (0,), (1,), (0, 1)):
            with self._profile_junction_fixture(modes) as (root, mounts):
                marker = (root / migration.PROFILE_MARKER).read_bytes()
                facts = migration.inspect_profile(root)
                self.assertEqual([p['mode'] for p in facts['registry_packages']],
                                 ['junction' if i in modes else 'absent' for i in (0, 1)])
                self.assertEqual(migration.validate_profile(root), root)
                with patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertEqual(migration.prepare_profile(root), root)
                    self.assertEqual(json.loads(output.getvalue())['profile_admission'], facts)
                self.assertEqual((root / migration.PROFILE_MARKER).read_bytes(), marker)
                # Exercise the same command/dry-run path without altering pinned root.
                with patch.object(migration, 'validate_receipt', return_value=self.receipt), \
                     patch.object(migration, 'validate_profile', side_effect=lambda: migration.inspect_profile(root)), \
                     patch.object(migration, 'inspect_profile', wraps=migration.inspect_profile) as inspect:
                    original_inspect = inspect._mock_wraps
                    inspect.side_effect = lambda path=root: original_inspect(root)
                    for mode in ('desktop', 'xr'):
                        command = migration.build_command(RUNTIME, mode)
                        self.assertEqual(command, migration.build_command(RUNTIME, mode))
                        tail = ['--portable-root', str(root)]
                        if mode == 'desktop': tail.append('--/app/hydra/renderSettings/saveUsdAttributes=false')
                        self.assertEqual(command[-len(tail):], tail)
                        with patch.object(migration.subprocess, 'Popen', side_effect=AssertionError('No dry-run launch')), \
                             patch.object(migration, 'prepare_profile', side_effect=AssertionError('No dry-run creation')), \
                             patch('sys.stdout', new_callable=io.StringIO) as output:
                            self.assertEqual(migration.main(['--kit-root', str(RUNTIME), '--mode', mode, '--dry-run']), 0)
                            data = json.loads(output.getvalue())
                            self.assertEqual(data['profile_admission'], facts)
                            self.assertEqual(data['environment_overrides'], {'OMNICLIENT_HUB_MODE': 'disabled'})
                # Both raw generated byte variants are admitted; no payload write.
                real_sha = migration.file_sha256
                generated = Path(policy['canonical_target']) / 'config/extension.gen.toml'
                for digest in (UIAPP_GENERATED_BASELINE_SHA, UIAPP_GENERATED_ORDERONLY_SHA):
                    with patch.object(migration, 'file_sha256', side_effect=lambda path, digest=digest:
                                      digest if Path(path) == generated else real_sha(path)):
                        self.assertEqual(migration.validate_profile(root), root)
        facts['registry_packages'][0]['mode'] = 'caller mutation'
        self.assertEqual(migration.inspect_profile()['registry_packages'][0]['mode'], 'junction')

    def test_profile_registry_junction_tampering_fails_closed(self):
        policy = self.profile_authority['supplemental_package_policy']
        target = Path(policy['canonical_target'])
        real_lstat, real_iterdir, real_resolve = Path.lstat, Path.iterdir, Path.resolve
        def stat_copy(path, **changes):
            value = real_lstat(path)
            names = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_ctime_ns', 'st_mtime_ns', 'st_file_attributes', 'st_reparse_tag')
            return types.SimpleNamespace(**{name: changes.get(name, getattr(value, name, None)) for name in names})
        with self._profile_junction_fixture((0,)) as (root, mounts):
            alias = mounts[0]
            # Unknown alias fails before any target descent (even a valid native junction).
            wrong = alias.with_name('omni.kit.uiapp-0.0.0+wrong')
            alias.rename(wrong); mounts[0] = wrong
            def no_target_descent(path):
                if path == target: raise AssertionError('Unknown mount was followed')
                return real_iterdir(path)
            with patch.object(Path, 'iterdir', no_target_descent):
                with self.assertRaisesRegex(ValueError, 'reparse'): migration.validate_profile(root)
            wrong.rename(alias); mounts[0] = alias
            for fault in ('plain', 'symlink', 'tag', 'missing_tag', 'wrong_target', 'broken', 'root', 'parent', 'marker',
                          'target', 'nested', 'size', 'identity'):
                calls = [0]
                def bad_stat(path, fault=fault):
                    if fault == 'plain' and path == alias: return stat_copy(path, st_file_attributes=16, st_reparse_tag=0)
                    if fault == 'symlink' and path == alias: return stat_copy(path, st_reparse_tag=0xA000000C)
                    if fault == 'tag' and path == alias: return stat_copy(path, st_reparse_tag=123)
                    if fault == 'missing_tag' and path == alias: return stat_copy(path, st_reparse_tag=None)
                    if fault == 'broken' and path == target: raise FileNotFoundError('broken target')
                    suspect = {'root': root, 'parent': alias.parent, 'marker': root / migration.PROFILE_MARKER,
                               'target': target, 'nested': target / 'config/extension.toml'}.get(fault)
                    if path == suspect: return stat_copy(path, st_file_attributes=0x410, st_reparse_tag=0xA0000003)
                    if fault == 'size' and path == target / 'PACKAGE-LICENSES/omni.kit.uiapp-LICENSE.md': return stat_copy(path, st_size=1)
                    if fault == 'identity' and path == alias:
                        calls[0] += 1
                        if calls[0] >= 4: return stat_copy(path, st_ino=0)
                    return real_lstat(path)
                def bad_resolve(path, *args, **kwargs):
                    return Path('C:/outside') if fault == 'wrong_target' and path == alias else real_resolve(path, *args, **kwargs)
                with patch.object(Path, 'lstat', bad_stat), patch.object(Path, 'resolve', bad_resolve):
                    with self.assertRaises((ValueError, OSError), msg=fault): migration.validate_profile(root)
            for file in policy['files']:
                corrupt = target / file['path']; real_sha = migration.file_sha256
                with patch.object(migration, 'file_sha256', side_effect=lambda path, corrupt=corrupt:
                                  '0' * 64 if Path(path) == corrupt else real_sha(path)):
                    with self.assertRaisesRegex(ValueError, 'payload changed'): migration.validate_profile(root)
            for fault in ('extra_file', 'extra_dir', 'missing_file', 'missing_dir'):
                def bad_inventory(path, fault=fault):
                    children = list(real_iterdir(path))
                    if path == target:
                        if fault == 'extra_file': children.append(target / 'unknown.txt')
                        if fault == 'extra_dir': children.append(target / 'unknown-dir')
                        if fault == 'missing_dir': children = [p for p in children if p.name != 'config']
                    if path == target / 'config' and fault == 'missing_file': children = [p for p in children if p.name != 'extension.toml']
                    return iter(children)
                def invented_stat(path):
                    if path == target / 'unknown.txt': return stat_copy(target / 'config/extension.toml')
                    if path == target / 'unknown-dir': return stat_copy(target / 'config')
                    return real_lstat(path)
                with patch.object(Path, 'iterdir', bad_inventory), patch.object(Path, 'lstat', invented_stat):
                    with self.assertRaises(ValueError, msg=fault): migration.validate_profile(root)
            # Failed admission never creates a profile or launches a native process.
            marker = (root / migration.PROFILE_MARKER).read_bytes()
            with patch.object(migration, 'validate_receipt', return_value=self.receipt), \
                 patch.object(migration, 'validate_profile', side_effect=ValueError('bad junction')), \
                 patch.object(migration.subprocess, 'Popen', side_effect=AssertionError('No failed launch')), \
                 patch.object(migration, 'prepare_profile', side_effect=AssertionError('No failed creation')), \
                 patch('sys.stderr', new_callable=io.StringIO):
                self.assertEqual(migration.main(['--kit-root', str(RUNTIME)]), 1)
            self.assertEqual((root / migration.PROFILE_MARKER).read_bytes(), marker)

if __name__ == '__main__':
    unittest.main()
