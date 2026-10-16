"""Prepare the scoped offline validation receipt runner."""
from pathlib import Path
OUT=Path(__file__).resolve().parent
text=(OUT.parent/'repair_08/run_validation.py').read_text(encoding='utf-8')
start=text.index('allowed=');end=text.index('\n',start)
text=text[:start]+"allowed={'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py'}"+text[end:]
text=text.replace('qa_cycle_7','qa_cycle_8').replace('7698673a303ad8e40dd1cac5720128af48b3cfb6ee1cdc4aa25917711b3276db','0dcd1b7452af16021cc598ec9bf826f500199efb25fc78bb78960c445869c4e3')
text=text.replace("('focused',['node','--test','--test-reporter=tap','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/media.test.mjs','clients/xr_participant/tests/security.test.mjs'])",
                  "('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v'])")
text=text.replace('unaffected_files=46','unaffected_files=48').replace('diagnostic_only_scope=True,','exact_runtime_and_public_status_scope=True,')
index=text.index('env=dict(')
assertion="old=(OUT/'media.py.before').read_bytes()\nassert old.replace(b\"result=[(runtime,'cloudxr')]\",b\"result=[(runtime,'cloudxr-webrtc')]\")== (ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py').read_bytes()\n"
text=text[:index]+assertion+text[index:]
(OUT/'run_validation.py').write_text(text,encoding='utf-8',newline='\n')
