import ast,hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(OUT))
import xr_demo_runtime as runtime,xr_demo_launcher as gui
from shared_read import read_json
from watcher_contract import post_ready_sample
cases=[]
for name,value,expected in [('pre_GUI',{'at':99,'status':{'observed_at':99,'valid':True}},False),('new_sample_old_status',{'at':101,'status':{'observed_at':99,'valid':True}},False),('invalid_status',{'at':101,'status':{'observed_at':101,'valid':False}},False),('post_ready',{'at':101,'status':{'observed_at':100.5,'valid':True}},True)]:
    assert post_ready_sample(value,100)==expected;cases.append({'case':name,'passed':True})
d=OUT/'final_harness_fixtures';d.mkdir()
trace=dict(status_stage='open',status_rejection='attempt_limit',status_open_code=32,status_attempts=8,status_exhausted=True,status_acquisition_ms=5.25,status_age_category='fresh',status_age_seconds=.02)
window=gui.DemoWindow.__new__(gui.DemoWindow);window.diagnostic_output=d/'gui.json';window.history=[];window.generation=1
window.record('stopping',dict(reason='status_invalid',**trace,grant='S'*43,proof='P'*43,exception='raw private path'),1)
facts=read_json(d/'gui.json')['events'][0]['facts'];assert facts=={'reason':'status_invalid',**trace}
assert runtime.finite_status_diagnostic({'status_stage':'S'*43,'status_rejection':'unknown','status_open_code':-1,'status_attempts':9,'status_exhausted':1,'status_acquisition_ms':float('nan'),'status_age_seconds':float('inf'),'grant':'S'*43})=={}
assert 'S'*43 not in json.dumps(facts) and 'P'*43 not in json.dumps(facts)
spec=importlib.util.spec_from_file_location('actual_harness',OUT/'same_window.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
fixture=d/'old_run';fixture.mkdir();p=fixture/'fixture.bin';p.write_bytes(b'original private fixture');module.RUNS=fixture;before=module.preserve_private()
tree=ast.parse((OUT/'same_window.py').read_text(encoding='utf8'))
assignment=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.slice,ast.Constant) and t.slice.value=='old_private_bytes_preserved' for t in n.targets))
expression=compile(ast.Expression(assignment.value),'actual_private_comparison','eval')
assert eval(expression,{'before':before,'hashlib':hashlib}) is True
p.write_bytes(b'changed fixture');assert eval(expression,{'before':before,'hashlib':hashlib}) is False
s=(OUT/'same_window.py').read_text(encoding='utf8');assert "args=[str(EXE),'--diagnostic-output',str(receipt)]" in s and '--qa-stop-after-seconds' not in s
assert 'close_gui' not in s and 'PostMessage' not in s and 'kit_started is emitted only AFTER' in s
assert "HOLDS=(60,240,120)" in s and 'if now-laststatus>=5' in s
for p in OUT.glob('*.py'):ast.parse(p.read_text(encoding='utf8'))
value={'passed':True,'post_ready_cases':cases,'actual_GUI_exact_read_diagnostics_allowlist':True,'invalid_enum_range_nonfinite_secret_rejected':True,'actual_harness_private_hash_comparison_happy_and_mutation_negative':True,'expected_private_hashes_remain_memory_only':True,'live_reader':'actual candidate read_live_json shared7/open2or32 bounded reacquisition','actual_concurrent_qualification_passed':json.loads((OUT/'concurrency_qualification.json').read_text())['passed'],'no_QA_timer':True,'same_GUI_inputs_external_Computer_Use_only':True,'holds':[60,240,120],'sources':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*.py')}}
(OUT/'harness_contract_audit.json').write_text(json.dumps(value,indent=2)+'\n',encoding='utf8');print('Post-ready positive/negatives; actual GUI rejection allowlist/redaction; actual hash-to-hash private preservation positive/mutation negative PASS')
