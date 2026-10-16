"""One entrypoint: strict public package admission before the frozen observer."""
import sys
sys.dont_write_bytecode=True
import json,os,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preflight import Checks,package_checks,effective_settings,profile_snapshot,atomic,ERRORS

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
        atomic(out/'effective_profile_settings.json',{'settings':values,'raw_profile':profile_snapshot(PROFILE)})
        checks.save(passed=True)
    except Exception as error:
        receipt_written=False
        try:
            checks.failure('public_package_preflight',error);receipt_written=True
        except Exception as failure:
            finite_failure('failure_receipt',failure)
        finally:
            try:complete(out,False,receipt_written,'public_package_preflight',error)
            except Exception as failure:finite_failure('completion_marker',failure)
            finally:app.post_quit(1)
        return False
    try:complete(out,True,True,'complete',None)
    except Exception as error:
        try:finite_failure('completion_marker',error)
        finally:app.post_quit(1)
        return False
    observe();return True

def finite_failure(phase,error):
    name=type(error).__name__
    print('TASK32_ADMISSION_FAILURE '+json.dumps({'phase':phase,'error_name':name if name in ERRORS else 'OTHER'}),flush=True)

def complete(out,passed,receipt_written,phase,error):
    name=type(error).__name__ if error is not None else None
    atomic(out/'package_admission_complete.json',{'complete':True,'passed':passed,'receipt_written':receipt_written,
           'phase':phase,'error_name':name if name in ERRORS or name is None else 'OTHER'})

def main():
    sys.path.insert(0,str(ROOT))
    import omni.kit.app,carb.settings
    from tools import launch_kit1103 as base
    out=Path(os.environ['TASK32_QA_OUT'])
    admit(omni.kit.app.get_app(),carb.settings.get_settings(),base,out,
          lambda:runpy.run_path(str(out/'native_observer.py'),run_name='__main__'))

if __name__=='__main__':main()
