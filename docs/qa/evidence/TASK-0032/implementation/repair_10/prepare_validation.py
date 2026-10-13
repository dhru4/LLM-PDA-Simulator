"""Prepare the five-file offline validation and preservation receipts."""
from pathlib import Path
OUT=Path(__file__).resolve().parent
text=(OUT.parent/'repair_09/run_validation.py').read_text(encoding='utf-8')
start=text.index('allowed=');end=text.index('\n',start)
text=text[:start]+"allowed={'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py','tools/serve_xr_participant.py','tests/test_xr_interface_web_host.py'}"+text[end:]
text=text.replace('qa_cycle_8','qa_cycle_9').replace('0dcd1b7452af16021cc598ec9bf826f500199efb25fc78bb78960c445869c4e3','415a9a5370dc2130d5cf3a7ae3c2e8624f9add19ed368cc1a5f53d2099cf598d')
start=text.index("old=(OUT/'media.py.before')");end=text.index('env=dict(',start);text=text[:start]+text[end:]
text=text.replace(" ('javascript',", " ('web_host',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_web_host.py','-v']),\n ('javascript',")
text=text.replace('unaffected_files=48','unaffected_files=46').replace('exact_runtime_and_public_status_scope=True,','approved_startup_and_signaling_scope=True,')
(OUT/'run_validation.py').write_text(text,encoding='utf-8',newline='\n')
