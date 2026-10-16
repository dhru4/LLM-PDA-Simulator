"""Seal final cycle7 observed failure without further QA or source repair."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'browser_run'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assert o.sha(OUT/'offline_sealed_hashes.json')=='6c11d85287201f91ae885a06f465e02c8fcc4936f0cefe0b33ada930a80ae9a5'
assert all(o.sha(OUT/p)==h for p,h in read(OUT/'offline_sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
history={}
for name,receipt in read(OUT/'history_before.json').items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008') else 'sealed_hashes.json'
    assert o.sha(base/sn)==receipt['seal_sha256'];seal=read(base/sn)
    assert all(o.sha(base/p)==h for p,h in seal.items())
    history[name]={'count':len(seal),'seal_sha256':receipt['seal_sha256'],'mismatches':[]}
assert sum(v['count'] for v in history.values())==838;o.save('history_final.json',history)
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(c['passed'] for c in checks)
exit=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json');credentials=read(RUN/'credentials_cleanup.json')
assert exit['natural'] and exit['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert credentials['removed'] and credentials['temporary_workspace_proof_absent']
assert read(RUN/'https_shutdown.json')['returned']
assert all(s['runtime_state']=='empty' and s['event_sequence']==0 and s['time_s']==0 and not s['xr_enabled'] and not s['xr_display'] for s in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert not any(t in (RUN/'kit.log').read_text(errors='replace') for t in ('[Error]','AssertionError','Traceback (most recent call last)'))
headers=read(RUN/'served_security_headers.json')['headers']
expected="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self' wss://localhost:19443 data:; media-src 'self' blob:; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
assert headers['Content-Security-Policy']==expected
boundary={'observed':'XR view lost. Demo may still be running. after one Enter XR','public_console_info_warn_error':read(RUN/'browser/public_logs.json'),'xrview_diagnostic':read(RUN/'browser/entry_initial.json')['diagnostics'],'cause':'UNKNOWN','source_observations':[{'file':'clients/xr_participant/app.js','line':118,'fact':'XRView onLost callback assigns COPY.stream_lost and paints feedback'},{'file':'clients/xr_participant/media.js','fact':'lost() may be invoked by WebGL context loss, onStreamStopped callback or a frame exception; it calls onLost then leave. Frame exceptions attempt finite frame diagnostic; stream-stop/context-loss paths need not emit that diagnostic.'}],'inference_limit':'Empty captured logs do not identify which loss path ran, prove signaling connection/close, or establish a vendor/runtime incompatibility. No hidden object/JS inspection or new request used.','source_hashes':{p:o.sha(ROOT/p) for p in ('clients/xr_participant/app.js','clients/xr_participant/media.js')},'actual_response_csp':headers,'previous_avif_fetch_error_recurred_in_captured_logs':False,'previous_csp_fix_is_not_media_pass':True}
o.save('loss_boundary.json',boundary)
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
assert sum(r['status']=='PASS_REUSED' for r in cp['checks'])==1
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh bounded native readiness and owner-enrolled IWER media-first attempt','loss_boundary':boundary}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')]
fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':7,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()}}
next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke').update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None)
next(r for r in cp['checks'] if r['check_id']=='T32-browser_xr_media').update(common,status='FAIL',valid=False,invalidation_reason='One IWER Enter XR reached XR view lost with no decoded native imagery; exact loss cause UNKNOWN')
cp['checks'].append(dict(common,check_id='T32-browser_connect',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Actual manual enrollment redirect, explicit dev route, one production Connect and catalog'))
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,overall_qa_complete=False,cumulative_cycle=7,conditional_repairs_used=1,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':7,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'observed':'Single IWER Enter XR reaches XR view lost; required native decoded stereo not observed','fresh_python_tests':485,'fresh_focused_security_tests':7,'fresh_repository_commands':4,'javascript_tests_reused':39,'fresh_native_assertions':15,'connect':'PASS_CURRENT','native_media':'FAIL','loss_cause':'UNKNOWN','diagnostic_log_limit':'No public info/warn/error or XRView diagnostic returned; no hidden runtime inspection','entry_attempts':1,'selection_or_trial_commands':0,'grant_remaining_at_stop_s':read(RUN/'stop.json')['remaining_seconds'],'source51_unchanged':True,'prior_qa838_and_probe12_unchanged':True,'offline36_seal_unchanged':True,'native_exit':0,'owned_cleanup_complete':True,'remaining_required':'Actual decoded stereo and simulated head/pinch participant lifecycle; separate native Meta; remaining native regression/security/edge/confidence','owner_new_repair_request':'Root separately reports one additional authorized investigation/repair after this seal; no cycle7 retry or source change','browser_score':2})
report='''# TASK-0032 cumulative QA7 — FAIL

**UNKNOWN**, first failed Tier3. One explicit IWER Enter XR reached “XR view lost. Demo may still be running.” Required native decoded cockpit/highway imagery was not observed. Public diagnostics do not establish the loss cause. No retry, selection/trial command, settings change or QA production repair.

## Observed flow and precise limits

Owner manually enrolled in existing task tab882453092; actual redirect observed21:51:39.262UTC. QA then navigated exact https://localhost:19444/participant/?dev=iwer BEFORE Connect. One production Connect displayed both approved catalog labels and Choose a demo at21:52:02.914UTC. One Enter XR initially exposed the simulated-input classification; the next captured observation21:52:23.812UTC showed XR view lost and the ordinary panel, with no decoded native scene. No successful both-view media or head/pinch action is claimed.

The actual verified-default-TLS readiness response has exactly connect-src self, wss://localhost:19443 and data:, with all other CSP directives and security headers unchanged. The prior AVIF Failed-to-fetch error did not recur in captured logs. That is not proof of media interoperability or full SDK startup. Existing public info/warn/error logs and bounded XRView diagnostic lookup returned empty. No exact signaling URL/status/close code or SDK connection state was exposed by those observations.

Source app.js:118 assigns stream-lost feedback through XRView.onLost. media.js has separate WebGL-context-loss, stream-stopped callback and frame-exception routes into lost(); frame exceptions attempt a finite diagnostic, whereas the other routes need not. Empty tool logs do not identify the executed route or prove vendor incompatibility. loss_boundary.json distinguishes those source facts from observed behavior. No hidden browser objects, runtime JavaScript, private API or additional request was used to infer an error.

Native remained EMPTY/IDLE,time0,event0,XR/displayoff with no HMI and no active scientific logger. Operational journal contains only its header. No catalog selection, Prepare, START, RESET or ABORT ran. Explicit stop21:53:12.534UTC had697.5650074481964grant seconds remaining, excluding absolute expiry. Ordinary navigation to enrollment invoked pagehide cleanup after the failure; no new XR request or lifecycle acceptance test. Owner task tab remains open.

## Independent validation and checkpoints

Original external anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and105 frozen obligations independently verified. Exact51-source checkpoint8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6 matched before/after. QA independently proved production bytes changed only by adding data: in connect-src; other49 sources unchanged from prior candidate.

Fresh focused security7, full Python485 and all four required repository commands PASS, exit0. Existing conservative fingerprints invalidated all four old commands; no old484 suite inherited. JavaScript39 PASS_REUSED through exact unchanged source/vendor/helper/authority/executable fingerprints and repository harness. Native public readiness/cleanup15 PASS_CURRENT; actual browser Connect PASS_CURRENT. Native/browser dependency snapshots and helper/input/config fingerprints are retained before/after, without profile exclusions or invented historical equality. offline36 sealed checkpoint remains exact; final phase checkpoint preserves completed portions and required NOT_EXECUTED cases.

## Cleanup, preservation and remaining scope

Kit12324 and HTTPS parent28844 naturally exited0; HTTPS shutdown returned. All15 native assertions passed, including sole editor service, same-context frame barrier, XR inactive, released writer/workers/subscription/claim, stopped timeline and unsaved stage closure. Original scene hash22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged; no Kit Error/assertion/traceback. Identity-aware cleanup found no remaining owned processes/listeners19443/19444/49100 and performed no kills. Only matching external control/interface/proof files removed; Root's approved temporary D proof absent. Persistent CA/cert/key/trust and owner processes remain untouched.

Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all838 earlier QA sealed files and portable-probe12 preserved. No Git or production edits. Raw logs and screenshots stay on disk.

Actual decoded both-view native media, simulated head-look/pinch catalog/PREPARE/START/completion/RESET/EXIT-ABORT/loss/reconnect, separate installed Meta native viewing, remaining native regression/compatibility/audit faults, Tier4 security/edges and confidence remain NOT_EXECUTED and block PASS. Browser score2/5 for observed portion: enrollment and Connect work, required media fails. No physical hardware/real-hand/eye claim. Root subsequently relayed a new owner-authorized additional repair request; this does not alter QA7 FAIL or authorize a further attempt in this run. Root owns classification and separate dispatch after sealing.

Evidence: browser_run/browser/entry_initial.json/jpg and media_failure.json/jpg; public_logs.json; served_security_headers.json; loss_boundary.json; native samples/checks/journal/full logs; exact cleanup/dependency receipts; phase_checkpoint_final.json and verdict.json.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA7 final — FAIL (2026-10-08)

Independent READY105/source51/history verified. Fresh focused7/Python485/four repository
commands PASS; JS39 exact PASS_REUSED via harness. New native15/15 and actual manual
enrollment/Connect PASS_CURRENT. First Tier3 failure: one explicit ?dev=iwer Enter XR
reached XR view lost at21:52:23.812UTC; no decoded native scene. Actual TLS CSP contains
approved data: token; old AVIF fetch error absent in captured logs. Public SDK logs and
finite XRView diagnostic empty. Classification UNKNOWN: source has multiple loss paths,
none individually observed. No vendor compatibility inference or retry/selection/trial.

Pagehide cleanup; stop21:53:12UTC with697.565grant seconds remaining. Kit12324/HTTPS28844
natural0, all15 cleanup assertions, no owned processes/listeners or kills; matching
ephemeral credentials removed. Source51/protected baseline/prior838 QA/probe12/offline36
seal unchanged. Required media/input/lifecycle, separate native Meta, native remainder,
Tier4/confidence NOT_EXECUTED block PASS. Evidence qa_cycle_7/report.md, verdict.json,
phase_checkpoint_final.json and sealed_hashes.json. Root relayed a newly owner-authorized
additional repair request; QA7 stays FAIL and no new attempt is authorized in this run.
Root owns subsequent routing; no source repair or Git by QA.

'''
assert '### Cumulative QA7 final — FAIL' not in text and text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal)
print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
