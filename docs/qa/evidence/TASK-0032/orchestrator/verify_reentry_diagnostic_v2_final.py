"""Root read-only final evidence verification, no tests/runtime or image comparison."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5]; E=ROOT/'docs/qa/evidence/TASK-0032'; O=E/'qa_cycle_18_reentry_diagnostic_v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
pins={'sealed_hashes.json':'cced3c7140341c6db4055b1b36d03a078acd9a50515109b0dc31cb1eb5ef6613','report.md':'c793d6bc3b3696a6ed38b003c52f3dc74e1122b227b8266157c0f84d2660b15d','verdict.json':'7c5bc13c5a9204d066a5a4774790909cf26ada91881cac8c060c2621c50d13a2','phase_checkpoint_final.json':'f0b5577383b0660165aa12f28e8d9b62b1d66901155858d2c6f89231d1b39c59'}
for p,h in pins.items():assert sha(O/p)==h,p
assert len(read(O/'sealed_hashes.json'))==105
count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
    entries=read(seal)
    for p,h in entries.items():
        path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
        assert sha(path)==h,str(path)
    count+=len(entries)
assert count==4076
checkpoint=E/'implementation/repair_17/sdk_factory_diagnostic/checkpoint-after.json'
assert sha(checkpoint)=='b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8'
files=read(checkpoint)['files']; assert len(files)==54
for p,facts in files.items():assert sha(ROOT/p)==facts['sha256'],p
before=read(O/'dependency_before.json');after=read(O/'dependency_after.json')
assert before['source']==after['source'] and before['static_pins']==after['static_pins'] and len(after['static_pins'])==89
for p,h in after['static_pins'].items():assert sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h,p
assert after['profile']['raw_sha256']=='98c96ab5da8223065282a40c209fec40568e2b4fd64735a3774c30c8d6cb46b2'
assert all(not f['present'] for f in after['profile']['settings'].values())
assert read(O/'verdict.json')['verdict']=='FAIL' and read(O/'verdict.json')['trial_count']==0
assert read(O/'supervisor_cleanup.json')['passed'] and not read(O/'supervisor_cleanup.json')['errors']
assert read(O/'credentials_cleanup.json')['all_absent'] and read(O/'credentials_cleanup.json')['persistent_TLS_untouched']
native=read(O/'native_checks.json');assert len(native)==34 and all(r['passed'] for r in native)
quality=read(O/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==1419 and not quality['failed'] and not quality['sample_overflow']
journals=[(O/name).read_bytes() for name in ('journal_connected_before.ndjson','journal_complete_exit_before.ndjson','journal_reconnected_before.ndjson')]
assert journals[0]==journals[1]==journals[2] and len(journals[0])==176
records=read(O/'console_enter2.json')['records']
assert any(r['timestamp']=='2026-10-11T03:04:35.806Z' and r['record']=={'kind':'sdk_factory','error_code':'RENDERER_INIT'} for r in records)
assert any(r['timestamp']=='2026-10-11T03:04:35.806Z' and r['record']=={'stage':'sdk_create_session','error_name':'Error','session_created':True,'sdk_factory_present':True,'cleanup_error_name':None} for r in records)
private=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
assert all(not (private/name).exists() for name in ('interface.json','control.json','enrollment-proof.txt'))
assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
receipt={'schema':'task32_root_reentry_diagnostic_v2_final','date':'2026-10-11','qa_verdict':'FAIL','failure_boundary':'sdk_factory RENDERER_INIT after second EMPTY WebXR session was created','underlying_cause':'UNKNOWN_PENDING_OWNER_AUTHORIZED_NARROW_RESEARCH','pins':pins,'verified':{'sealed_entries':count,'current_sealed':105,'prior_sealed':3971,'source_files':54,'static_pins':89,'native_assertions':34,'samples':1419,'journal_byte_identical':True,'zero_world_commands_trials':True,'credentials_absent':True,'strict_cleanup':'PASS'},'owner_direction':'Stop screenshot comparison; continue known reconnect repair in same routed cycle17. No new independent error is attributed.','profile_after':after['profile'],'counter':{'regular_production_repairs':17,'increment':0},'full_task_pass':False,'git_actions':False,'next_stage':'Existing Research: exact public WebGL/SDK source-backed causal design, then supported minimum Implementation and frozen Pre-QA/affected independent QA. No speculative canvas resets/error draining/vendor patches.'}
dest=E/'orchestrator/qa18_reentry_diagnostic_v2_final_checkpoint.json';assert not dest.exists()
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest),'sealed_entries':count,'runtime_rerun':False}))
