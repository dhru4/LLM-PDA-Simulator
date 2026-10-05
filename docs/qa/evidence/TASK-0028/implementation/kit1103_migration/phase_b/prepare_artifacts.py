"""Copy approved lock inputs and form self-contained candidate provenance."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[7]
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
EVIDENCE = Path(__file__).resolve().parent
BASE = EVIDENCE.parent
RESOLUTION_SHA = '8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
resolution_path = BASE / 'phase_a2/resolution_receipt.json'
assert sha(resolution_path) == RESOLUTION_SHA
resolution = json.loads(resolution_path.read_text())
archive = json.loads((BASE / 'phase_a/archive_receipt.json').read_text())
static = json.loads((BASE / 'phase_a/static_receipt.json').read_text())
folder = ROOT / 'apps/kit1103'
folder.mkdir(parents=True, exist_ok=True)
apps = []
for name, entry in zip(('llmpda.sim.kit', 'llmpda.sim.xr.kit'), resolution['apps']):
    source = NEW / 'source/apps' / name
    assert sha(source) == entry['post_resolution_sha256']
    data = source.read_bytes()
    if name.endswith('.xr.kit'):
        data += b'\n[settings.app.hydra.renderSettings]\nsaveUsdAttributes = false\n'
    target = folder / name
    assert not target.exists()
    target.write_bytes(data)
    source.write_bytes(data)  # Exact approved staging input, not a resolver refresh.
    apps.append({'path': str(target.relative_to(ROOT)).replace('\\', '/'),
        'sha256': sha(target), 'source_path': str(Path(entry['source']).relative_to(ROOT)).replace('\\', '/'),
        'source_sha256': entry['source_sha256'], 'resolved_copy_sha256': entry['post_resolution_sha256'],
        'generated_lock': entry['generated_lock']})
sources = [{'path': name, 'sha256': sha(ROOT / name)} for name in (
    'tools/launch_simulator.py', 'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py',
    'apps/application_provenance.json')]
meta = [{'path': str(Path('D:/MetaXR') / name), 'sha256': sha(Path('D:/MetaXR') / name)}
        for name in ('meta_openxr_simulator.json', 'SIMULATOR.dll', 'MetaXRSimulator.exe')]
receipt = {'schema': 'llmpda_kit1103_provenance_v1', 'task_id': 'TASK-0028',
    'template_commit': '0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de',
    'template_origin': static['official_origin'], 'checkout': str(NEW),
    'runtime_root': str(NEW / '_build/windows-x86_64/release'),
    'kit_build': '110.3.0+feature.371399.00c488ae.gl', 'kit_hash': '00c488ae',
    'platform': 'windows-x86_64', 'python_abi': 'cp312', 'python_version': '3.12.13',
    'kernel_target': static['resolved_kernel'], 'kernel_archive_sha256': archive['archive_sha256'],
    'kernel_members': [{'path': m['path'], 'bytes': m['bytes'], 'sha256': m['sha256']} for m in archive['members']],
    'resolution_receipt_sha256': RESOLUTION_SHA,
    'resolved_packages': resolution['new_complete_resolved_cache'],
    'official_origins': resolution['observed_official_https_origins'],
    'apps': apps, 'source_inputs': sources, 'meta_files': meta,
    'meta_file_version': '207.0.0.18.123',
    'routing_setting': '/app/hydra/renderSettings/saveUsdAttributes',
    'xr_routing_value': False, 'desktop_routing_value': True,
    'routing_lifetime': 'XR process; no per-view restoration',
    'runtime_peers': ['omni.usd.schema.render_settings.rtx', 'omni.kit.viewport.utility',
                      'omni.kit.xr.core', 'omni.kit.xr.system.openxr'],
    'integrity_scope': 'Complete frozen kernel members and resolved package files; local hashes, not publisher signatures.'}
target = folder / 'application_provenance.json'
target.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'provenance_sha256': sha(target), 'apps': apps, 'packages': len(receipt['resolved_packages'])}))
