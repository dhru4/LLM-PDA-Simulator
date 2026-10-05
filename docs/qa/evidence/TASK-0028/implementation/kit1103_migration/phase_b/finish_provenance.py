"""Prove official staging byte equality before sealing final physical target."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
RUNTIME = NEW / '_build/windows-x86_64/release'
TARGET = NEW / '_verification/packman-isolated/chk/kit-kernel/110.3.0+feature.windows-x86_64.release'
def sha(p):
    digest = hashlib.sha256()
    with p.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(data)
    return digest.hexdigest()
path = ROOT / 'apps/kit1103/application_provenance.json'
assert sha(path) == '1501f9ae9e21f28ef8d5996a17451f6c1b98d8066cc941f0be5a7f928933005d'
value = json.loads(path.read_text())
old_target = value['kernel_target']
assert (RUNTIME / 'kit').resolve() == TARGET.resolve()
for member in value['kernel_members']:
    assert sha(TARGET / member['path']) == member['sha256'], member['path']
packages = value['resolved_packages']
assert {p.name for p in (RUNTIME / 'extscache').iterdir() if (p / 'config/extension.toml').is_file()} == {p['id'] for p in packages}
for package in packages:
    folder = RUNTIME / 'extscache' / package['id']
    assert folder.resolve() == Path(package['target']).resolve()
    for member in package['files']:
        assert sha(folder / member['path']) == member['sha256'], str(folder / member['path'])
for app in value['apps']:
    staged = RUNTIME / 'apps' / Path(app['path']).name
    assert sha(staged) == app['sha256'], staged
value['kernel_target'] = str(TARGET)
value['kernel_previous_acquisition_target'] = old_target
value['checkout_inputs'] = [{'path': str(NEW / relative), 'sha256': sha(NEW / relative)}
    for relative in ('premake5.lua', 'repo.toml', 'tools/deps/kit-sdk.packman.xml', 'tools/deps/repo-deps.packman.xml')]
tooling = json.loads((OUT.parent / 'phase_a2/tooling_receipt.json').read_text())
value['declared_toolchain'] = tooling['declared_tools']
value['bootstrap_toolchain_identity'] = tooling['bootstrap_identity_files']
path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
(RUNTIME / 'exts').mkdir(exist_ok=True)
record = {'old_kernel_target': old_target, 'final_kernel_target': str(TARGET),
    'kernel_frozen_members_matched': len(value['kernel_members']), 'packages_matched': len(packages),
    'package_frozen_files_matched': sum(len(p['files']) for p in packages),
    'final_app_hashes_match_staging': True, 'graph_version_delta': 'NONE',
    'final_provenance_sha256': sha(path), 'empty_exts_directory_created': str(RUNTIME / 'exts'),
    'prior_receipts_mutated': False, 'runtime_acceptance': 'NOT_EXECUTED'}
(OUT / 'staging_byte_equality.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
