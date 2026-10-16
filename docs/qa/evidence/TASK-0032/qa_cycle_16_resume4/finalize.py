import json,hashlib,sys,datetime
from pathlib import Path
R=Path(__file__).resolve().parent;E=R.parent;B=R/'browser_run';ROOT=R.parents[4];sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(R/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
count=0
for d,v in read(R/'history_before.json').items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13','qa_cycle_16_resume3'} else 'sealed_hashes.json'
 assert sha(E/d/sn)==v['seal_sha256'];seal=read(E/d/sn);assert all(sha(E/d/p)==h for p,h in seal.items());count+=len(seal)
assert count==2120
source=read(B/'source_after.json');assert not source['mismatches'];assert not read(B/'preservation_after.json')['failures']
checks=read(B/'native_checks.json');assert len(checks)==27 and all(x['passed'] for x in checks)
assert read(B/'exit.json')['natural'] and read(B/'exit.json')['code']==0
assert read(B/'credentials_cleanup.json')['removed'] and read(B/'https_shutdown.json')['returned'];clean=read(R/'final_owned_cleanup.json');assert not clean['owned_processes'] and not clean['listeners']
samples=[json.loads(x) for x in (B/'native_samples.ndjson').read_text().splitlines()];vis=[x for x in samples if x['warning_source_visible'] and x['media']['warning_view']['visible']]
assert vis and all(not x['media']['warning_view']['failed'] for x in samples)
profile=read(B/'control_profile.json');assert profile['evidence_quality']=='usable' and profile['restored'];profile.pop('records',None)
receipts=[json.loads(x) for x in (B/'command_journal.ndjson').read_text().splitlines() if x.strip()];receipts=[{k:r[k] for k in ('phase','command','accepted','resulting_state','reason','server_receive_monotonic_ns','server_receive_utc_ns') if k in r} for r in receipts if 'command' in r]
save('trial_summary.json',{'one_trial':True,'receipts':receipts,'visible_samples':len(vis),'native_visible_first':vis[0]['utc'],'native_visible_last':vis[-1]['utc'],'native_time_first':vis[0]['time_s'],'native_time_last':vis[-1]['time_s'],'complete_samples':sum(x['trial_state']=='COMPLETE' for x in samples),'post_reset':read(R/'browser/post_reset_native.json'),'image_burst':read(R/'browser/warning_capture_ledger.json'),'late_image':read(R/'browser/warning_current.json'),'pixel_warning_verdict':'UNKNOWN; capture intervals do not overlap native source/view visible samples; host clocks do not prove optical timing'})
v={'verdict':'FAIL','scope':'Focused warning acquisition, overall Task7 incomplete','classification_recommendation':'TEST_ERROR','regular_cycle':15,'qa_unblock_attempt':16,'first_failed_tier':3,'failure':'Unpaced20-frame burst exhausted in1.266s before3s TOR; late screenshot captured after native warning cleared. Required positive both-view warning pixels unproved.','production_absence_claim':False,'secondary_qa_issue':'Capture closure retained prior output path; six NEW unsealed files relocated with exact hashes and all80 old sealed bytes verified','native27_pass':True,'package79_pass':True,'quality':profile,'samples':len(samples),'one_START':True,'one_RESET':True,'natural_exit0':True,'owned_cleanup':True,'source54_exact':True,'prior2120_exact':True,'next':'Root-approved QA-only pacing/explicit output correction to be reviewed before a new bounded run; no product repair inferred'};save('verdict.json',v)
save('preservation_final.json',{'source54_exact':True,'prior2120_exact':True,'protected':read(B/'preservation_after.json')})
before=read(B/'dependency_before_launch.json');after=read(B/'dependency_after.json');save('runtime_final_comparison.json',{'before_profile':before['profile'],'after_profile':after['profile'],'exclusions':[],'native_reuse_requires_independent_dependency_review':True})
evidence={str(p.relative_to(R)):sha(p) for p in list(B.glob('*.json'))+[B/'native_samples.ndjson',B/'command_journal.ndjson']+list((R/'browser').glob('*')) if p.is_file()}
facts=q.fingerprint(ROOT,list(source['sha256'])+[(B/p).relative_to(ROOT).as_posix() for p in read(R/'runtime_recipe_frozen.json')['files']],{'source_checkpoint':'db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60','recipe_sha256':sha(R/'runtime_recipe_frozen.json'),'runtime_before':before,'runtime_after':after,'scene_sha256':read(B/'exit.json')['scene_sha256'],'evidence':evidence,'input':'unchanged earlyTOR3s fixed_visual_only unique synthetic context, no threshold changes'})
cp=read(R/'phase_checkpoint_offline.json')
passed={'T32-native_media_admission','T32-browser_connect','T32-browser_decoded_stereo_subset','T32-control_timing_quality','T32-native_teardown_subset','T32-simulated_head_pinch_selection','T32-browser_prepare_ui','T32-browser_start_completion_subset','T32-native_observer_quality','T32-warning_native_package_admission'}
for row in cp['checks']:
 if row['check_id'] in passed:
  row.update(status='PASS_CURRENT',valid=True,candidate=source,origin={'task':'TASK-0032','cycle':16,'commit':row['origin']['commit'],'attempt':'resume4'},fingerprint_facts=facts,dependency_facts={'before':before,'after':after},evidence=evidence,scope='Current focused subset only; positive warning pixels and full Task7 coverage remain unproved');row['invalidation_reason']=None;row.pop('provenance',None)
 if row['check_id'] in {'T32-streamed_HMI_visibility','T32-warning_capture_qualification'}:row.update(status='FAIL',valid=False,reason='TEST_ERROR capture timing; visual warning output UNKNOWN, no absence claim')
cp.update(state='SCOPED_FAIL',verdict='FAIL',classification='TEST_ERROR',first_failed_tier=3,overall_qa_complete=False,executed_subsets=v);assert not q.validate_checkpoint(cp);q.save_checkpoint(R/'phase_checkpoint_final.json',cp)
(R/'report.md').write_text('''# Focused warning acquisition — scoped FAIL / TEST_ERROR

Package79, native admission and all27 native checks passed. Actual decoded cockpit/highway in both views, simulated head-look/pinch selection, PREPARE/READY, exactly one confirmed START, real scheduled3s TOR, natural completion/logging, and one confirmed RESET to time0/empty events passed. Native source/view reported visible together from simulation3.239–6.792s and hidden after expiry/RESET, without view failure. The full active-stereo30.015s quality window passed0.7591% measured cost/max1.6192ms and clean monitor release;2256 samples retained without overflow/failure.

Required positive warning pixels remain UNKNOWN. The screenshot API returned about50ms/frame; the unpaced20-frame burst exhausted at21:05:21.200 after starting21:05:19.934, before native source/view visibility21:05:23.497–27.024. The later screenshot was21:05:27.975–28.121, after clear. Native boolean presentation is not pixel proof. No absence/product-rendering failure is inferred. No second START occurred. Proposed correction is an explicitly current-output-bound, monotonic deadline-paced0–10s capture schedule within unchanged12s/24-image/4MiB-each/64MiB caps.

A retained browser capture closure wrote six NEW current-run files into the prior browser directory. They were absent from the prior80-file seal and were moved without overwrite into this run with hash receipts; every sealed prior byte remains exact. Future calls must take their destination explicitly.

Kit24236 exited naturally0; HTTPS9644 returned; all owned resources/stage and listeners/PIDs are released. Exactmatching ephemeral credentials and Root's Dproof are gone, persistent TLS untouched. Source54 and prior2120 sealed files passed final preservation. Raw profile differences remain recorded without exclusion. Eight offline phases remain PASS_REUSED and ten current functional subsets are machine checkpointed with source/helper/runtime/input/evidence facts. FullTask7, streamed warning pixels, separate native Meta/audio, remaining security/lifecycle/confidence gates are incomplete. Regular count15 is unchanged under the owner QA-unblock exception.
''',encoding='utf-8')
seal={p.relative_to(R).as_posix():sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'};save('sealed_hashes.json',seal);print(json.dumps({'files':len(seal),'seal':sha(R/'sealed_hashes.json'),'report':sha(R/'report.md'),'verdict':sha(R/'verdict.json'),'checkpoint':sha(R/'phase_checkpoint_final.json')}))
