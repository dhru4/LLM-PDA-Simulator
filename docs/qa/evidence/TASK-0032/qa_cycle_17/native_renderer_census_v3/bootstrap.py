"""Strict unchanged public package checks before zero-trial renderer lifetime diagnostic."""
import json,os,runpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,os.environ['TASK32_META_AUDIO_ROOT'])
import omni.kit.app,carb.settings
from tools import launch_kit1103 as base
from preflight import Checks,package_checks,atomic

app=omni.kit.app.get_app();out=Path(os.environ['TASK32_META_AUDIO_OUT'])
checks=Checks(out/'native_package_admission.json')
try:
    provenance=base.load_provenance()
    base.validate_live_runtime(app,carb.settings.get_settings(),provenance,verify_configs=True)
    packages={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']}
    package_checks(app.get_extension_manager(),json.loads((HERE/'package_manifest.json').read_text()),packages,checks)
    checks.save(passed=True)
    atomic(out/'package_admission_complete.json',{'complete':True,'passed':True,'receipt_written':True})
except Exception as error:
    try:
        checks.failure('native_meta_package_preflight',error)
        atomic(out/'package_admission_complete.json',{'complete':True,'passed':False,'receipt_written':True})
    finally:
        app.post_quit(1)
else:
    runpy.run_path(str(HERE/'native_lifetime.py'),run_name='__main__')
