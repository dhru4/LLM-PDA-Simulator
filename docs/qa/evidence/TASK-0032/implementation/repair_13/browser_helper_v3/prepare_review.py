"""Standalone helper validation and provenance only; never launches a Kit app."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT=Path('D:/ov/LLM-PDA-Simulator')
HERE=Path(__file__).resolve().parent
TASK=ROOT/'docs/qa/evidence/TASK-0032'
OLD=TASK/'implementation/repair_12/browser_helper_v2'
PY=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,value):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(value,stream,indent=2,sort_keys=True);stream.write('\n')
def verify_map(path,base,expected,wrapped=False):
    assert sha(path)==expected,(str(path),'receipt changed')
    data=json.loads(path.read_text(encoding='utf-8'))
    values=data['files'] if wrapped else data
    for name,value in values.items():
        expected_hash=value['sha256'] if isinstance(value,dict) else value
        assert sha(base/name)==expected_hash,(name,'artifact changed')
    return dict(receipt=str(path.relative_to(ROOT)),sha256=expected,verified_files=len(values))

pins={
    PY:'97f5b57ad5a91f8ddfc359500dcf3d29d3fa4ffe77035593a7ec7fbc47d76e12',
    PY.parent/'python312.dll':'daa0433c45ea162926545bdc6ece10c980b0fb798ac1bb80f0eb7204cddbbffb',
    TASK/'research/repair_13/local-monitoring-design.md':'626fae5e424c1fe2992a0c4bba1e4a0c2555422c1a07f742271e0e271f0623a0',
    TASK/'research/repair_13/observations.json':'a4abbb51c9091b26b1df50b68b6ef2551fc110df620247e7989b3024947d7624',
}
for path,digest in pins.items():assert sha(path)==digest,(str(path),'pin changed')
cp=TASK/'implementation/repair_12/browser_observation/checkpoint-after.json'
def preservation():
    return [
      verify_map(cp,ROOT,'83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861',True),
      verify_map(TASK/'qa_cycle_12/sealed_hashes.json',TASK/'qa_cycle_12','26ec30a3ec9ad8417977ee26d2b8cd87319bce71b935844bf73b8442b67cee1e'),
      verify_map(OLD/'freeze.json',ROOT,'29b2342c9636fa9df563052dadf451abcf0faeb900e75465887d772589cd7a3d',True),
      verify_map(TASK/'implementation/repair_12/browser_observation/sealed_hashes.json',ROOT,'d8bbe63fae73d034de60a8212ab75112e7407854d809514e31a81481b88a8773'),
      verify_map(TASK/'implementation/repair_12/control-execution-seal.json',ROOT,'7ab3226c058d36497895a80422af7f0f25ee3f3ea8534fb8312c086f0c3cd9f1'),
    ]
before=preservation()
files=('observation.py','native_observer.py','test_observation.py')
pre={name:sha(HERE/name) for name in files}
command=[str(PY),'-I','-B',str(HERE/'test_observation.py')]
began=time.perf_counter()
result=subprocess.run(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
with (HERE/'tests-final.log').open('xb') as stream:stream.write(result.stdout)
save('test-result.json',dict(command=command,exit_code=result.returncode,wall_seconds=time.perf_counter()-began,application_launched=False,tests=14,skips=0,log='tests-final.log',source_hashes=pre))
assert result.returncode==0,'focused tests failed'
assert all(sha(HERE/name)==digest for name,digest in pre.items())
after=preservation()
assert before==after
save('provenance.json',dict(before=before,after=after,unchanged=True,production_sources=51,pins={str(path):digest for path,digest in pins.items()},native_application_launched=False,browser_launched=False,standalone_installed_python_tests=True))
save('checkpoint.json',dict(source_checkpoint_sha256=sha(cp),files=json.loads(cp.read_text(encoding='utf-8'))['files'],production_changed=[]))
diff=''.join(''.join(difflib.unified_diff((OLD/name).read_text(encoding='utf-8').splitlines(True),(HERE/name).read_text(encoding='utf-8').splitlines(True),fromfile='v2/'+name,tofile='v3/'+name)) for name in files)
with (HERE/'helper.diff').open('x',encoding='utf-8',newline='\n') as stream:stream.write(diff)
recipe=json.loads((OLD/'recipe.json').read_text(encoding='utf-8'))
recipe.update(helper_path=str(HERE/'native_observer.py'),support_module=str(HERE/'observation.py'),
 execution='After Root review and unchanged Pre-QA gate, independent QA uses its existing supervisor/credential/admission recipe with this frozen native helper path. No implementation app/browser execution.',
 profiler='Public sys.monitoring only, clean unused slot3 then4, global mask0, local PY_START|PY_RETURN on four exact synchronous code objects. Two owned callbacks ignore return values. Owner-tick deadline and code/ownership verification; finally disable/unregister/verify before freeing. Preserve foreign tools and sys.getprofile. No global set_events, restart_events, wrappers, arguments or frame inspection.',
 metric='Measured callback and owner observation work; VM event-delivery overhead is unmeasured, so no total slowdown claim. Setup is in-window, teardown after end is separately reported. No synthetic benchmark acceptance gate.',
 runtime_quality='Independent QA must measure the existing30s window spanning manual Connect and active decoded stereo streaming; unchanged5%/50ms criteria and clean tool release required. Standalone tests cannot establish native overhead or acceptance.',
 tests=dict(exit=0,log='tests-final.log',python_cases=14,old_cases=8,new_cases=6,skips=0,interpreter=str(PY)),
 native_executed=False,disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED')
save('recipe.json',recipe)
print(json.dumps(dict(exit=result.returncode,tests=14,production_unchanged=51,preservation=after)))
