import hashlib, json, sys
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader
EXE=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
OUT=Path(__file__).resolve().parent
archive=CArchiveReader(str(EXE))
pyz_key=next(name for name in archive.toc if name.endswith('.pyz'))
pyz=archive.open_embedded_archive(pyz_key)
required=['urllib.request','urllib.error','http.client','asyncio','dataclasses','hmac','tarfile']
record=dict(exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(),embedded_archive=pyz_key,pure_module_count=len(pyz.toc),modules={name:name in pyz.toc for name in required},dynamic_import_path='xr_demo_runtime.import_originals -> launch_xr_interface -> fetch_xr_participant_dependencies -> urllib.request')
(OUT/'bundle_module_inspection.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
