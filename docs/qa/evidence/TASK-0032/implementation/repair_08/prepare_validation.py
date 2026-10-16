"""Prepare this scoped validation runner from the retained receipt format."""
from pathlib import Path
OUT=Path(__file__).resolve().parent
text=(OUT.parent/'repair_07/run_validation.py').read_text(encoding='utf-8')
text=text.replace("allowed={'tools/serve_xr_participant.py','tests/test_xr_interface_web_host.py'}",
    "allowed={'clients/xr_participant/media.js','clients/xr_participant/app.js','clients/xr_participant/tests/media.test.mjs','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/security.test.mjs'}")
text=text.replace('qa_iwer_resume_20261008_02','qa_cycle_7').replace(
    'fc974a433b870982bd676b51dd52732d8dff6d52dd2b8a221d26d87a47e2e8af','7698673a303ad8e40dd1cac5720128af48b3cfb6ee1cdc4aa25917711b3276db')
start=text.index('# Production bytes differ only')
end=text.index('env=dict(',start)
text=text[:start]+text[end:]
text=text.replace("('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_web_host.py','-v'])",
    "('focused',['node','--test','--test-reporter=tap','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/media.test.mjs','clients/xr_participant/tests/security.test.mjs'])")
text=text.replace('unaffected_files=49','unaffected_files=46').replace('production_exact_token_only=True,','diagnostic_only_scope=True,')
(OUT/'run_validation.py').write_text(text,encoding='utf-8',newline='\n')
