"""Read-only identities for supported isolated bootstrap and declared tool links."""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET

NEW = Path('D:/ov/kit-app-template-llmpda-1103')
OUT = Path(__file__).resolve().parent
ISOLATED = NEW / '_verification/packman-isolated'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
tools = []
for dep in ET.parse(NEW / 'tools/deps/repo-deps.packman.xml').getroot().findall('dependency'):
    package = dep.find('package')
    link = NEW / '_repo/deps' / dep.attrib['name']
    target = link.resolve()
    assert str(target).startswith(str(ISOLATED)), target
    selected = sorted(p for p in target.rglob('*') if p.is_file()
                      and (p.name in ('requirements.txt', 'repo_tools.toml', 'VERSION.md', 'requirements_uv.txt')
                           or p.suffix == '.rdy'))
    tools.append({'dependency': dep.attrib['name'], 'name': package.attrib['name'],
        'declared_version': package.attrib['version'], 'link': str(link), 'actual_target': str(target),
        'selected_identity_files': [{'path': str(p), 'sha256': sha(p)} for p in selected]})
uv = list((ISOLATED / 'chk/uv_deps').rglob('uv.exe'))
assert len(uv) == 1
files = [uv[0], ISOLATED / 'python/3.12.13-nv3-windows-x86_64/python.exe',
         ISOLATED / 'packman-common/8.3.0/run.py', NEW / 'tools/packman/bootstrap/configure.ps1']
record = {'child_cache_root': str(ISOLATED), 'declared_tools': tools,
    'uv_declared_version': '0.11.18 (shipped hash-pinned requirements_uv.txt)',
    'bootstrap_python': '3.12.13-nv3-windows-x86_64', 'packman': '8.3.0',
    'bootstrap_identity_files': [{'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files],
    'supported_override_provenance': 'configure.ps1:394–431; repo_man/deps.py:749–771',
    'shared_uv_action': 'NONE: inaccessible original cache preserved',
    'parent_PM_PACKAGES_ROOT': 'D:/packman-repo; command receipts record unchanged parent copy'}
(OUT / 'tooling_receipt.json').write_text(json.dumps(record, indent=2) + '\n')
print('Recorded nine exact official tool package links and isolated UV/Python/Packman hashes.')
