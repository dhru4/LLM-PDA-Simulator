import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
history={}
for name in ('qa_cycle_0','qa_cycle_1','qa_cycle_2','qa_environment_resume_20261007','qa_cycle_3','qa_cycle_4','qa_cycle_4_resume_20261008'):
    base=OUT.parent/name;seal=read(base/('operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008') else 'sealed_hashes.json'));bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad;history[name]={'count':len(seal),'mismatches':bad}
o.save('history_final.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json');assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert read(RUN/'credentials_cleanup.json')['removed']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
log=(RUN/'kit.log').read_text(errors='replace');assert not any(x in log for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'platform':read(RUN/'current_platform_identity.json'),'profile_exclusions':[],'scope':'Fresh native integration readiness/cleanup and actual owner-enrolled production Connect; one normal XR entry failed'}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()}
common={'origin':{'task':'TASK-0032','cycle':4,'continuation':'second owner enrollment resume20261008','commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':evidence}
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke');row.update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None)
cp['checks'].append(dict(common,check_id='T32-browser_connect',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Owner manual redirect plus one production Connect/catalog and stable UI observations; no exact timer/request-count claim'))
cp['checks'].append(dict(common,check_id='T32-native_meta_entry',status='FAIL',valid=False,invalidation_reason='One normal EnterXR displayed XR unavailable; Meta remained ready with no session; exact caught error unknown'))
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,overall_qa_complete=False,prior_pass_observations_preserved=True,original_cycles_used=3,additional_cycles_used=1)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':4,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'offline_pass_reused':5,'current_native_observer_assertions':15,'production_connect':'PASS_CURRENT','normal_meta_xr_entry':'FAIL','caught_exception_captured':False,'meta_session_displayed':False,'grant_remaining_at_later_stop_s':read(RUN/'stop.json')['remaining_seconds'],'source51_unchanged':True,'history':history,'natural_exit':0,'resources_credentials_clean':True,'remaining_required':'Meta visual/headlook/pinch; separate IWER/native decodedstereo; fullnative remaining; edge/security; confidence','browser_score':2,'one_more_owner_authorized_cycle_remaining':True})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA cycle4 final — FAIL (2026-10-08)

Same incompletecycle4 resumed after operator coordination; independent READY105,
source51 and all prior seals exact. Five offline phases PASS_REUSED. Fresh current
native readiness/cleanup15 passed, Kit17100/HTTPS31660 naturally exited0.
Owner manually enrolled in actual tab882453092 (agent enroll tab remained unused).
Clean normal production Connect succeeded, both catalog labels and Choose a demo
stable across observations. No devquery/IWER installed.

First failedTier3: one EnterXR displayed XR unavailable at17:22:44.064UTC. No
permission prompt or console error/warning observed; caught exception unrecorded.
Actual Meta screenshot shows runtime enabled/ready, no session/participant panel.
Classification UNKNOWN; do not assert a particular API/compatibility cause.
Native remained EMPTY/IDLE,time0,event0,XR/displayoff; journal header only.
Grant still591.489722s valid at later stop, excluding absolute expiry.

No select/Prepare/lifecycle/pinch, no retry/IWER substitute. Remaining Meta UI,
IWER/decodedstereo/fullnative remainder/Tier4/confidence NOT_EXECUTED, block PASS.
All owned resources released, stage unsaved, no kills; exact ephemeral credentials
removed, persistent TLS trust and owner tab/processes preserved. Prior manual-wait
and failed cycles remain immutable; source51/protected baseline unchanged.
Evidence qa_cycle_4_resume_20261008_02/report.md, verdict.json, phase_checkpoint_final.json,
browser/Meta images and raw native logs. Root owns routing of remaining additional2/2;
no production repair or automatic successor by QA.

'''
assert '### Cumulative QA cycle4 final — FAIL' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
