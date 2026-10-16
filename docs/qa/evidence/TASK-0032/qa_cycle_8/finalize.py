"""Finalize QA8's single failed media attempt; no further test or repair."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'browser_run'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assert all(o.sha(OUT/p)==h for p,h in read(OUT/'offline_sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
history={}
for name,r in read(OUT/'history_before.json').items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==r['seal_sha256'];seal=read(base/sn);assert all(o.sha(base/p)==h for p,h in seal.items())
    history[name]={'count':len(seal),'seal_sha256':r['seal_sha256'],'mismatches':[]}
assert sum(v['count'] for v in history.values())==924;o.save('history_final.json',history)
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(c['passed'] for c in checks)
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==0 and not clean['remaining_owned'] and not clean['relevant_listeners']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert all(s['runtime_state']=='empty' and s['event_sequence']==0 and s['time_s']==0 and not s['xr_enabled'] and not s['xr_display'] for s in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert not any(t in (RUN/'kit.log').read_text(errors='replace') for t in ('[Error]','AssertionError','Traceback (most recent call last)'))
failure=read(RUN/'browser/media_failure.json');records=failure['records'];assert len(records)==2 and all(r['bytes']<=512 for r in records)
assert [r['record']['event'] for r in records]==['view_loss','loss_cleanup']
assert [r['record']['cleanup'] for r in records]==['pending','complete']
for r in records:
    v=r['record'];assert v['trigger']=='sdk_stream_stopped' and v['code']==3237093890 and v['reason_code'] is None
    assert v['sdk_state']=='Initialized' and not v['stream_started'] and v['session_created'] and v['cleanup_error_name'] is None
mapping={'url':'https://docs.nvidia.com/cloudxr-sdk/latest/usr_guide/cloudxr_js/troubleshooting.html','section':'Signaling connection fails (error 0xC0F22202)','access_date':'2026-10-08','independently_read':True,'code':3237093890,'hex':'0xC0F22202','pinned_sdk_symbol':'StreamerSignInFailure','interpretation':'Generic WebSocket signaling connection establishment failure','limitation':'Does not identify certificate, endpoint/path, authentication/cookie, proxy admission, upstream listener or other underlying cause. No additional runtime/network request or settings change.'}
o.save('public_code_interpretation.json',mapping)
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
for row in cp['checks']:
    if row['status']=='PASS_CURRENT':row.pop('provenance',None)
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'One authenticated explicit IWER media attempt after fresh native readiness','actual_diagnostics':records,'code_interpretation':mapping}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':8,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()}}
next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke').update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None)
next(r for r in cp['checks'] if r['check_id']=='T32-browser_connect').update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None)
next(r for r in cp['checks'] if r['check_id']=='T32-browser_xr_media').update(common,status='FAIL',valid=False,invalidation_reason='SDK stream-stopped before stream-start, code3237093890; no native imagery. Known generic signaling failure, underlying cause UNKNOWN')
cp['checks'].append(dict(common,check_id='T32-loss_diagnostic_capture',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Actual two finite public strings,264/268bytes: sdk_stream_stopped pending then complete; does not imply media acceptance'))
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,overall_qa_complete=False,cumulative_cycle=8,latest_owner_cycles_used=1,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':8,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'known_boundary':'SDK stream-stopped/signaling connection establishment failure before stream start','underlying_cause':'UNKNOWN','actual_records':records,'fresh_python_tests':485,'fresh_javascript_tests':44,'fresh_repository_commands':4,'pass_reused':0,'fresh_native_assertions':15,'production_connect':'PASS_CURRENT','native_decoded_media':'FAIL','entry_attempts':1,'selection_or_trial_commands':0,'grant_remaining_at_stop_s':read(RUN/'stop.json')['remaining_seconds'],'source51_unchanged':True,'prior_qa924_and_probe12_preserved':True,'offline33_seal_preserved':True,'natural_exit':0,'owned_cleanup_complete':True,'remaining_required':'Actual decoded stereo and simulated-input lifecycle; separate Meta native; remaining native regression/security/edge/confidence','no_automatic_ninth_cycle':True,'recommended_route':'HUMAN_REVIEW_REQUIRED; proposed bounded signaling-boundary investigation only after owner/Root authorization','browser_score':2})
report='''# TASK-0032 cumulative QA8 — FAIL

**UNKNOWN**, first failed Tier3. One authenticated IWER entry displayed local panels over black, then XR view lost. Required decoded native cockpit/highway imagery did not appear. The new diagnostic proves an SDK stream-stop callback before stream start. Code mapping narrows this to generic signaling connection failure; its underlying cause remains unknown. No retry, selection command or production repair.

## Actual failure evidence

Owner manually enrolled in task tab882453092; redirect observed22:15:39.612UTC. Exact /participant/?dev=iwer navigation preceded one Connect. Catalog/Choose a demo observed22:16:00.036UTC. One Enter XR at22:16:08.279UTC produced local stereo panels and approved simulated-input wording, but no native scene. At22:16:16.549UTC the documented public console returned one264-byte string:

event=view_loss; trigger=sdk_stream_stopped; error_present=true; error_name=Error;
code=3237093890; reason_code=null; sdk_state=Initialized; stream_started=false;
session_created=true; cleanup=pending; cleanup_error_name=null.

At22:16:16.553UTC the268-byte loss_cleanup string retained those first-loss facts and reported cleanup=complete, cleanup_error_name=null. Both are tool-observed fixed JSON strings, not owner transcription or hidden-object inspection. No stream_started record was emitted. Initialized is the captured SDK snapshot; do not substitute Disconnected or infer normal stop. The source code's generation/attempt guards and first-loss latch are tested independently; this single actual trace does not cover all triggers.

Read-only interpretation, separate from raw observation: pinned SDK SHA c8849de91ffa06abddc282f64d2b406f6e27b135ac567d473b6397d3634b1a7a maps0xC0F22202 to StreamerSignInFailure. NVIDIA's [CloudXR.js troubleshooting](https://docs.nvidia.com/cloudxr-sdk/latest/usr_guide/cloudxr_js/troubleshooting.html#signaling-connection-fails-error-0xc0f22202) identifies this as generic signaling connection failure. It does not distinguish browser/TLS/proxy/authentication/path/upstream causes. No endpoint status, handshake headers/body, raw callback message/stack or extra network attempt was captured. No vendor-version, codec or scientific fault inferred.

Actual verified-TLS response retains the approved narrow data: CSP and other security headers. Native samples stay EMPTY/IDLE,time0,event0,XR/displayoff; operational journal header only, no HMI/logger activity. No selection/Prepare/START/RESET/ABORT executed. Ordinary pagehide disposal followed the recorded successful loss cleanup. Explicit owned stop22:17:00.955UTC left727.3674600124359grant seconds, excluding absolute grant expiry.

## Tests and preservation

Independent frozen gate READY105, exact external anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and source51 checkpoint98047595f3dba994e713fd576547c74d9717c2982fff49791d59025821b1d48d verified. Exact five diagnostic source/test changes and unchanged other46 including CSP/server/vendor proven. Every old offline fingerprint includes changed app/media/test bytes; harness INVALIDATED all five, with no retrospective dependency-map narrowing. Fresh JS44/Python485 and all four repository commands passed. No old result represented as current; zero PASS_REUSED in this cycle.

Fresh native readiness/cleanup15 assertions PASS_CURRENT, browser Connect PASS_CURRENT and narrow actual finite-diagnostic capture PASS_CURRENT. Runtime/profile/input/helper/config facts recorded before/after without exclusions. Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all924 prior QA files plus portable-probe12 and current offline33 seal remain byte-exact. Earlier failures and accepted evidence unchanged.

## Cleanup and required gaps

Kit35768 and HTTPSparent16920 naturally exited0, HTTPS shutdown returned. All15 native assertions passed: current viewport/frame barrier and sole editor service, XR inactive, released workers/writer/subscription/claim, stopped timeline and unsaved stage close. Scene22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged. No Kit Error/assertion/traceback. Identity checks show no owned processes/listeners19443/19444/49100; no kills. Exact matching ephemeral control/interface/proof removed; approved D proof absent. Persistent CA/cert/key/trust and owner processes/browser tab unchanged.

Strict first-failure stop leaves actual decoded both-view media, simulated head/pinch catalog/PREPARE/START/completion/RESET/EXIT-ABORT/loss/reconnect, separate native Meta viewing, remaining native regression/compatibility/audit faults, Tier4 security/edge and final confidence NOT_EXECUTED. They block PASS. Browser score2/5: enrollment/Connect/local panels work, required native media fails. No physical-headset or real-hand/eye claim.

Recommended handoff: HUMAN_REVIEW_REQUIRED after exhausted latest owner cycle. Proposed next investigation, only if separately authorized, should discriminate the signaling chain using bounded sanitized status/counters and existing public contracts while retaining exact TLS/auth/route policy; no speculative repair or ninth attempt. QA performed only the allowed static code/official-document mapping after failure. Root owns any new authorization and routing. No Git, production changes or further runtime actions.

Evidence: browser_run/browser/media_failure.json/jpg; media_observation.json/jpg; entry_initial/connected receipts; native samples/checks/journal and full logs; served_security_headers.json; code_mapping_source.json; public_code_interpretation.json; cleanup/runtime/helper receipts; final checkpoint/verdict and seal.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA8 final — FAIL (2026-10-08)

Independent READY105/source51/history verified. Exact old offline fingerprints all
INVALIDATED by diagnostic app/media/test changes; fresh JS44/Python485/four commands PASS.
New native15/15 and actual manual enrollment/Connect PASS_CURRENT. One ?dev=iwer Enter XR
displayed local panels on black then lost view. Tool-captured finite diagnostic22:16:16.549:
sdk_stream_stopped, Error, code3237093890, reasonnull, stateInitialized, stream_startedfalse,
session_createdtrue; cleanup pending then complete22:16:16.553, no cleanup error. Strings
264/268bytes. Pinned SDK/public NVIDIA mapping0xC0F22202 establishes generic signaling
failure; underlying cause UNKNOWN. No decoded native scene, selection/trial or retry.

Stop22:17:00.955UTC with727.367s grant remaining; Kit35768/HTTPS16920 natural0,15/15cleanup,
no owned processes/listeners/kills. Matching ephemeral credentials gone. Source51/prior924
QA/probe12/offline33/protected baseline preserved. Required media/input/lifecycle, separate
native Meta, native remainder/security/edge/confidence NOT_EXECUTED. Full report/verdict/
checkpoint/seal in qa_cycle_8. Recommend HUMAN_REVIEW_REQUIRED; no automatic ninth cycle.
Any bounded signaling investigation/proposal needs separate Root/owner routing. No Git or
production repair; QA stopped all runtime and edits after sealing.

'''
assert '### Cumulative QA8 final — FAIL' not in text and text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal);print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
