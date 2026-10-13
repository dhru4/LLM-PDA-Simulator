from pathlib import Path
HERE=Path(__file__).resolve().parent
source=(HERE.parent/'production/validate.py').read_text(encoding='utf-8')
source=source.replace("ALLOWED={'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py'}", "ALLOWED={'clients/xr_gateway/wss_transport.js','clients/xr_participant/app.js','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/security.test.mjs'}")
source=source.replace("commands=[('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v']),", "commands=[('focused',['node','--test','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/security.test.mjs']),")
source=source.replace('unaffected49_unchanged','unaffected47_unchanged')
source=source.replace("    return dict(qa11_96_unchanged=True", "    seal=OUT.parent/'control-execution-seal.json'\n    assert sha(seal)=='7ab3226c058d36497895a80422af7f0f25ee3f3ea8534fb8312c086f0c3cd9f1'\n    for name,digest in json.loads(seal.read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest,name\n    return dict(control_observation91_unchanged=True,qa11_96_unchanged=True")
(HERE/'validate.py').write_text(source,encoding='utf-8',newline='\n')
