"""One owned public-enumeration process, no retries and no application changes."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
import public_enumeration_probe as probe

OUT=Path(__file__).resolve().parent

def main():
    # Parent preflight does not load OpenXR; child repeats all checks before load.
    facts=probe.preflight()
    probe.emit_file('stageb-preflight.json',facts)
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    identity=dict(supervisor_pid=os.getpid(),parent_pid=os.getppid(),launch_utc=started,
                  executable=facts['python'],probe_sha256=probe.digest(OUT/'public_enumeration_probe.py'),
                  supervisor_sha256=probe.digest(Path(__file__)),timeout_seconds=30,output_limit_bytes=256*1024,
                  stdout_stderr='discarded; only fixed safe JSON receipts retained')
    # Exclusive marker prevents an accidental second attempt after any outcome.
    probe.emit_file('stageb-once-marker.json',identity)
    began=time.monotonic();process=None;timed_out=False
    try:
        process=subprocess.Popen([str(probe.TRUSTED_PYTHON),str(OUT/'public_enumeration_probe.py')],
                                 stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        identity['pid']=process.pid
        probe.emit_file('stageb-owned-process.json',identity)
        try:code=process.wait(timeout=max(.001,30-(time.monotonic()-began)))
        except subprocess.TimeoutExpired:
            timed_out=True
            # Popen retains the handle for this exact newly-owned process.
            process.kill();code=process.wait(timeout=5)
        identity.update(exit_code=code,timed_out=timed_out,elapsed_seconds=round(time.monotonic()-began,3),natural_exit=not timed_out)
    except BaseException as error:
        if process is not None and process.poll() is None:
            process.kill();process.wait(timeout=5)
        identity.update(launch_or_supervision_failure=type(error).__name__ if type(error).__name__ in {'OSError','TimeoutExpired','PermissionError'} else 'OTHER')
    finally:
        after=dict(source=probe.source_identity(),runtime=probe.runtime_identity(),environment_override_presence=probe.environment_presence())
        probe.require(after['source']==facts['source'] and after['runtime']==facts['runtime'] and after['environment_override_presence']==facts['environment_override_presence'])
        child_files=[OUT/'stageb-child-identity.json',OUT/'stageb-result.json']
        identity['retained_child_output_bytes']=sum(path.stat().st_size for path in child_files if path.exists())
        probe.require(identity['retained_child_output_bytes']<=256*1024)
        probe.emit_file('stageb-after.json',after)
        probe.emit_file('stageb-supervisor-result.json',identity)
    if (OUT/'stageb-result.json').exists():
        result=json.loads((OUT/'stageb-result.json').read_text(encoding='ascii'))
        print(json.dumps(dict(status=result['status'],calls=result['calls'],capabilities=result['capabilities'],extension_count=len(result['extensions']),source51_unchanged=True,runtime_unchanged=True)))
    else:print(json.dumps(dict(status='no_safe_child_result',source51_unchanged=True,runtime_unchanged=True)))
    return 0 if identity.get('exit_code')==0 and not timed_out else 1

if __name__=='__main__':sys.exit(main())
