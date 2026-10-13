"""One entrypoint: strict public package admission before the frozen observer."""
import sys
sys.dont_write_bytecode=True
import json,os,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preflight import Checks,package_checks,effective_settings,profile_snapshot

ROOT=Path('D:/ov/LLM-PDA-Simulator')
PROFILE=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')

def admit(app,settings,base,out,observe):
    checks=Checks(out/'native_package_admission.json')
    try:
        provenance=base.load_provenance()
        base.validate_live_runtime(app,settings,provenance,verify_configs=True)
        recipe=json.loads((out/'package_manifest.json').read_text())
        packages={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']}
        package_checks(app.get_extension_manager(),recipe,packages,checks)
        values=effective_settings(settings,checks)
        from preflight import atomic
        atomic(out/'effective_profile_settings.json',{'settings':values,'raw_profile':profile_snapshot(PROFILE)})
        checks.save(passed=True)
    except Exception as error:
        checks.failure('public_package_preflight',error)
        app.post_quit(1);return False
    observe();return True

def main():
    sys.path.insert(0,str(ROOT))
    import omni.kit.app,carb.settings
    from tools import launch_kit1103 as base
    out=Path(os.environ['TASK32_QA_OUT'])
    admit(omni.kit.app.get_app(),carb.settings.get_settings(),base,out,
          lambda:runpy.run_path(str(out/'native_observer.py'),run_name='__main__'))

if __name__=='__main__':main()
