#!/usr/bin/env python3
"""Explicit pinned Kit110.3 launch; source-only constructor and static receipts."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RECEIPT = ROOT / 'apps/kit1103/application_provenance.json'
PROVENANCE_SHA256 = '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151'
KIT_BUILD = '110.3.0+feature.371399.00c488ae.gl'
KIT_HASH = '00c488ae'
RESOLUTION_SHA256 = '58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f'
ROUTING_SETTING = '/app/hydra/renderSettings/saveUsdAttributes'
PORTABLE_ROOT = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103')
PROFILE_MARKER = '.llmpda-task3-owner.json'
PROFILE_IDENTITY = {'schema': 'llmpda_task3_portable_profile_v1', 'task_id': 'TASK-0028',
                    'portable_root': PORTABLE_ROOT.as_posix(),
                    'template_commit': '0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de',
                    'resolution_receipt_sha256': RESOLUTION_SHA256}
PROFILE_MARKER_BYTES = (json.dumps(PROFILE_IDENTITY, sort_keys=True, indent=2) + '\n').encode()

# A pure source module; no IExt package, native runtime or simulator instance.
spec = importlib.util.spec_from_file_location('_llmpda_migration_launch_simulator', ROOT / 'tools/launch_simulator.py')
launch_simulator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launch_simulator)

def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(data)
    return digest.hexdigest()

def load_provenance(receipt=DEFAULT_RECEIPT):
    data = Path(receipt).read_bytes()
    if hashlib.sha256(data).hexdigest() != PROVENANCE_SHA256:
        raise ValueError('Migration provenance differs from the pinned candidate')
    value = json.loads(data)
    if (value['schema'] != 'llmpda_kit1103_provenance_v1' or value['kit_build'] != KIT_BUILD
            or value['kit_hash'] != KIT_HASH or value['resolution_receipt_sha256'] != RESOLUTION_SHA256
            or value['platform'] != 'windows-x86_64' or value['python_abi'] != 'cp312'
            or value['python_version'] != '3.12.13' or value['xr_routing_value'] is not False
            or value['portable_root'] != PORTABLE_ROOT.as_posix()
            or value['child_environment_overrides'] != {'OMNICLIENT_HUB_MODE': 'disabled'}
            or len(value['resolved_packages']) != 214 or len(value['kernel_members']) != 4959):
        raise ValueError('Incomplete or unsupported migration provenance')
    return value

def _verify(path, expected):
    if file_sha256(path) != expected:
        raise ValueError(f'Pinned migration input changed: {path}')

def validate_receipt(kit_root, receipt=DEFAULT_RECEIPT, *, repo_root=ROOT):
    """Verify complete frozen local bytes; never launch or resolve dependencies."""
    value = load_provenance(receipt)
    runtime, root = Path(kit_root).resolve(), Path(repo_root).resolve()
    if runtime != Path(value['runtime_root']).resolve():
        raise ValueError('Migration requires the exact new runtime; no legacy fallback')
    if (Path(value['checkout']) / '.git/HEAD').read_text().strip() != value['template_commit']:
        raise ValueError('Pinned template commit changed')
    for entry in value['checkout_inputs']:
        _verify(entry['path'], entry['sha256'])
    for entry in value['apps']:
        _verify(root / entry['path'], entry['sha256'])
        _verify(root / entry['source_path'], entry['source_sha256'])
    for entry in value['source_inputs']:
        _verify(root / entry['path'], entry['sha256'])
    for entry in value['meta_files']:
        _verify(entry['path'], entry['sha256'])
    kernel = runtime / 'kit'
    if kernel.resolve() != Path(value['kernel_target']).resolve():
        raise ValueError('Pinned kernel target changed')
    for member in value['kernel_members']:
        _verify(kernel / member['path'], member['sha256'])
    actual_ids = {p.name for p in (runtime / 'extscache').iterdir() if (p / 'config/extension.toml').is_file()}
    if actual_ids != {p['id'] for p in value['resolved_packages']}:
        raise ValueError('Resolved package graph is incomplete or changed')
    for package in value['resolved_packages']:
        path = runtime / 'extscache' / package['id']
        # Windows package junctions are expected. Compare canonical targets;
        # is_symlink False does not establish absence of a reparse point.
        if path.resolve() != Path(package['target']).resolve():
            raise ValueError(f'Package target changed: {package["id"]}')
        for member in package['files']:
            _verify(path / member['path'], member['sha256'])
    for directory in ('exts', 'extscache'):
        if not (runtime / directory).is_dir():
            raise ValueError(f'Missing staged runtime directory: {directory}')
    return value

def runtime_identity():
    return sys.platform, struct.calcsize('P'), tuple(sys.version_info[:3])

def _reject_reparse(path):
    if path.is_symlink() or (path.exists() and getattr(path.lstat(), 'st_file_attributes', 0) & 0x400):
        raise ValueError(f'Portable profile reparse path is unsupported: {path}')

def _profile_registry_policy():
    # No caller allowlist: policy bytes must pass the production provenance pin.
    policies = load_provenance()['profile_registry_packages']
    if len(policies) != 1: raise ValueError('Unsupported profile registry policy')
    return policies[0]

def _identity(path):
    value = path.lstat()
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_ctime_ns, value.st_mtime_ns,
            getattr(value, 'st_file_attributes', None), getattr(value, 'st_reparse_tag', None))

def _is_reparse(value):
    return bool(getattr(value, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)

def _inspect_registry_junction(path, policy):
    before = _identity(path)
    value = path.lstat()
    if (not _is_reparse(value) or not stat.S_ISDIR(value.st_mode)
            or not getattr(value, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_DIRECTORY
            or getattr(value, 'st_reparse_tag', None) != policy['required_reparse_tag']):
        raise ValueError(f'Approved package entry must be an exact mount-point directory junction: {path}')
    target = Path(policy['canonical_target'])
    boundary = Path(policy['physical_ancestor_boundary'])
    if path.resolve() != target.absolute():
        raise ValueError(f'Profile registry target changed: {path}')
    link = str(path.readlink())
    if target != boundary / target.name:
        raise ValueError('Unsupported physical registry boundary')
    for part in (target, boundary):
        _reject_reparse(part)
        if not stat.S_ISDIR(part.lstat().st_mode): raise ValueError('Registry target is not a physical directory')
    if target.resolve() != target.absolute():
        raise ValueError('Physical registry target has redirected ancestors')
    target_identity, boundary_identity = _identity(target), _identity(boundary)
    directories, files, hashes = set(), set(), {}
    expected = {entry['path']: entry for entry in policy['files']}
    stack = [target]
    while stack:
        directory = stack.pop()
        for entry in sorted(directory.iterdir()):
            value = entry.lstat()  # Inspect before descending; never follow nested links.
            relative = entry.relative_to(target).as_posix()
            if _is_reparse(value) or stat.S_ISLNK(value.st_mode):
                raise ValueError(f'Nested registry reparse entry: {entry}')
            if stat.S_ISDIR(value.st_mode):
                if relative not in policy['directories']: raise ValueError(f'Unexpected registry directory: {entry}')
                directories.add(relative); stack.append(entry)
            elif stat.S_ISREG(value.st_mode):
                pin = expected.get(relative)
                if pin is None or value.st_size != pin['bytes']:
                    raise ValueError(f'Unexpected registry payload: {entry}')
                before_file = _identity(entry)
                digest = file_sha256(entry)
                if digest not in pin['sha256'] or _identity(entry) != before_file:
                    raise ValueError(f'Registry payload changed: {entry}')
                files.add(relative); hashes[relative] = digest
            else:
                raise ValueError(f'Unsupported registry payload type: {entry}')
    if directories != set(policy['directories']) or files != set(expected):
        raise ValueError('Registry payload inventory is incomplete')
    if (_identity(path) != before or str(path.readlink()) != link
            or path.resolve() != target.absolute()):
        raise ValueError('Registry junction identity or target changed during validation')
    _reject_reparse(target)
    _reject_reparse(boundary)
    if _identity(target) != target_identity or _identity(boundary) != boundary_identity:
        raise ValueError('Physical registry directory identity changed during validation')
    return {'mode': 'junction', 'target': target.as_posix(), 'reparse_tag': policy['required_reparse_tag'], 'files': hashes}

def inspect_profile(portable_root=PORTABLE_ROOT):
    """Detached read-only facts for the pinned root and exact registry mounts."""
    path = Path(portable_root)
    if not path.is_absolute() or path.absolute() != PORTABLE_ROOT.absolute():
        raise ValueError('Portable profile requires the exact pinned root')
    for part in (path, *path.parents):
        _reject_reparse(part)
        if part == PORTABLE_ROOT.parents[1]: break
    if path.resolve() != PORTABLE_ROOT.absolute():
        raise ValueError('Portable profile escapes its pinned root')
    policy = _profile_registry_policy()
    facts = {name: {'relative_path': name, 'mode': 'absent'} for name in policy['allowed_relative_paths']}
    if path.exists():
        if not path.is_dir(): raise ValueError('Portable profile is not a directory')
        marker = path / PROFILE_MARKER
        _reject_reparse(marker)
        if not marker.is_file() or marker.read_bytes() != PROFILE_MARKER_BYTES:
            raise ValueError('Portable profile lacks exact task ownership; never adopt or reset old data')
        root_identity, marker_identity = _identity(path), _identity(marker)
        stack = [path]
        while stack:
            directory = stack.pop()
            for entry in sorted(directory.iterdir()):
                value = entry.lstat()
                relative = entry.relative_to(path).as_posix()
                if relative in facts:
                    facts[relative].update(_inspect_registry_junction(entry, policy))
                elif _is_reparse(value) or stat.S_ISLNK(value.st_mode):
                    raise ValueError(f'Portable profile reparse path is unsupported: {entry}')
                elif stat.S_ISDIR(value.st_mode): stack.append(entry)
                elif not stat.S_ISREG(value.st_mode): raise ValueError(f'Unsupported profile entry: {entry}')
        if (_identity(path) != root_identity or _identity(marker) != marker_identity
                or marker.read_bytes() != PROFILE_MARKER_BYTES):
            raise ValueError('Profile root or ownership marker changed during validation')
    return {'path': path.as_posix(), 'mode': 'owned' if path.exists() else 'absent',
            'registry_packages': list(facts.values())}

def validate_profile(portable_root=PORTABLE_ROOT):
    inspect_profile(portable_root)
    path = Path(portable_root)
    return path

def prepare_profile(portable_root=PORTABLE_ROOT):
    """Actual-launch boundary only: create a new exclusive task-owned root."""
    path = validate_profile(portable_root)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        validate_profile(path)
        try:
            path.mkdir()
        except FileExistsError:
            return validate_profile(path)
        with (path / PROFILE_MARKER).open('xb') as stream:
            stream.write(PROFILE_MARKER_BYTES)
    result = validate_profile(path)
    print(json.dumps({'profile_admission': inspect_profile(path)}, sort_keys=True))
    return result

def build_child_environment(parent=None):
    environment = dict(os.environ if parent is None else parent)
    environment['OMNICLIENT_HUB_MODE'] = 'disabled'
    return environment

def launch(command):
    prepare_profile()
    child = subprocess.Popen(command, cwd=ROOT, env=build_child_environment())
    try:
        return child.wait()
    except KeyboardInterrupt:
        print(f'Launch interrupted; Kit PID {child.pid} may still be running.', file=sys.stderr)
        return 130

def validate_live_runtime(app, settings, provenance, *, verify_configs=False):
    """Supported public readbacks only; no settings or USD writes."""
    version, build_hash = app.get_kit_version(), app.get_kit_version_hash()
    if version != KIT_BUILD or build_hash != KIT_HASH:
        raise RuntimeError(f'Unsupported actual Kit identity: {version!r}, {build_hash!r}')
    if runtime_identity() != ('win32', 8, (3, 12, 13)):
        raise RuntimeError('Unsupported actual Windows/Python ABI identity')
    routing = settings.get(ROUTING_SETTING)
    if routing is not False:
        raise RuntimeError(f'Startup render routing must be exactly False; actual={routing!r} ({type(routing).__name__})')
    manager = app.get_extension_manager()
    peers = {}
    packages = {p['id'].split('-', 1)[0]: p for p in provenance['resolved_packages']}
    for name in provenance['runtime_peers']:
        package = packages[name]
        enabled_id = manager.get_enabled_extension_id(name)
        if not isinstance(enabled_id, str) or not enabled_id:
            raise RuntimeError(f'Required runtime peer is not enabled: {name}')
        native_dict = manager.get_extension_dict(enabled_id)
        # Public omni.ext packing code uses this exact dictionary key.
        package_id = native_dict['package/packageId'] if native_dict else None
        path = manager.get_extension_path(enabled_id)
        if (package_id != package['id'] or not isinstance(path, str) or not path
                or Path(path).resolve() != Path(package['target']).resolve()):
            raise RuntimeError(f'Unsupported enabled runtime package: {name}: {package_id!r}, {path!r}')
        if verify_configs:
            _verify(Path(path) / 'config/extension.toml', package['config_sha256'])
        peers[name] = {'enabled_id': enabled_id, 'package_id': package_id, 'path': path}
    return {'kit_version': version, 'kit_hash': build_hash, 'routing': routing, 'peers': peers}

def build_command(kit_root, mode='desktop', *, receipt=DEFAULT_RECEIPT, repo_root=ROOT):
    validate_receipt(kit_root, receipt, repo_root=repo_root)
    validate_profile()
    command = launch_simulator.build_command(kit_root, mode, repo_root=repo_root)
    apps = Path(repo_root).resolve() / 'apps'
    command[1] = str(apps / 'kit1103' / launch_simulator.APP_FILES[mode])
    index = command.index(str(apps))
    assert command[index - 1] == '--ext-folder'
    command[index] = str(apps / 'kit1103')
    command += ['--portable-root', str(PORTABLE_ROOT)]
    if mode == 'desktop':
        command.append('--/app/hydra/renderSettings/saveUsdAttributes=false')
    return command

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kit-root', required=True, type=Path)
    parser.add_argument('--mode', choices=('desktop', 'xr'), default='desktop')
    parser.add_argument('--migration-receipt', type=Path, default=DEFAULT_RECEIPT)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    try:
        command = build_command(args.kit_root, args.mode, receipt=args.migration_receipt)
        if args.dry_run:
            print(json.dumps({'argv': command, 'migration_receipt': str(args.migration_receipt.resolve()),
                              'environment_overrides': {'OMNICLIENT_HUB_MODE': 'disabled'},
                              'profile_admission': inspect_profile()}, indent=2))
            return 0
        return launch(command)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f'Migration launch error: {exc}', file=sys.stderr)
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
