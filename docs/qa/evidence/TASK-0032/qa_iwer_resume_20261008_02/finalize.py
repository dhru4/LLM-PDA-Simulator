"""Seal independent IWER media failure; no runtime test or source repair."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q; OUT=o.OUT; ROOT=o.ROOT; RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
history={}
for name,receipt in read(OUT/'history_before.json').items():
    base=OUT.parent/name
    sn='operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008') else 'sealed_hashes.json'
    assert o.sha(base/sn)==receipt['seal_sha256'];seal=read(base/sn)
    bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad
    history[name]={'count':len(seal),'seal_sha256':receipt['seal_sha256'],'mismatches':bad}
o.save('history_final.json',history)
probe=OUT.parent/'implementation/repair_06'
assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
o.save('probe_preservation_final.json',{'count':12,'unchanged':True})
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json')
assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
cred=read(RUN/'credentials_cleanup.json');assert cred['removed'] and cred['temporary_workspace_proof_absent']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert not any(x in (RUN/'kit.log').read_text(errors='replace') for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
failure=read(RUN/'browser/media_failure.json');boundary=read(RUN/'csp_source_boundary.json')
assert failure['entry_attempts']==1 and failure['selection_attempts']==0 and failure['sdk_errors']
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
assert sum(r['status']=='PASS_REUSED' for r in cp['checks'])==5
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh native readiness/cleanup, owner-enrolled Connect and local IWER stereo panel; required decoded native media failed','authority_review_sha256':'ce19b75725b1d4980deb421ed96116998d3a9a7394253c4d4788c1fff69ff167','failure':failure,'source_boundary':boundary}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')]
fp=q.fingerprint(ROOT,paths,meta)
evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()}
common={'origin':{'task':'TASK-0032','cycle':6,'continuation':'explicit IWER desktop route, coordinated enrollment resume','commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':evidence}
next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke').update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None)
cp['checks'].append(dict(common,check_id='T32-browser_connect',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Owner manual redirect and one production Connect/catalog observation'))
cp['checks'].append(dict(common,check_id='T32-iwer_local_entry',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='One explicit dev IWER entry; two local panel views and simulated-input label only; no decoded native media or hand/head command acceptance'))
browserrow=next((r for r in cp['checks'] if r['check_id']=='T32-browser_xr_media'),None)
if browserrow is None:
    browserrow=dict(check_id='T32-browser_xr_media');cp['checks'].append(browserrow)
browserrow.update(common,status='FAIL',valid=False,invalidation_reason='Required native decoded stereo absent; SDK platform detector data: AVIF fetch rejected before stream-client creation')
cp.update(verdict='FAIL',classification='IMPLEMENTATION_ERROR',classification_provenance='Source-supported integration diagnosis; exact browser CSP violation not captured',first_failed_tier=3,overall_qa_complete=False,cumulative_cycle=6,conditional_implementation_repairs_used=0,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':6,'verdict':'FAIL','classification_recommendation':'IMPLEMENTATION_ERROR','first_failed_tier':3,'observed_failure':'CloudXR SDK platform detection Failed to fetch; both XR backgrounds black, no decoded native scene','source_supported_inference':'SDK data: AVIF GET conflicts with served connect-src; explicit CSP rejection reason not exposed','exact_browser_csp_violation_captured':False,'offline_pass_reused':5,'fresh_native_assertions':15,'browser_connect':'PASS_CURRENT','iwer_local_entry':'PASS_CURRENT','native_decoded_stereo':'FAIL','entry_attempts':1,'selection_trial_commands':0,'grant_remaining_at_stop_s':read(RUN/'stop.json')['remaining_seconds'],'source51_unchanged':True,'prior_qa_files_preserved':sum(v['count'] for v in history.values()),'portable_probe12_preserved':True,'native_exit':0,'resources_credentials_clean':True,'remaining_required':'simulated head/pinch selection and lifecycle; separate native Meta; remaining native regression, security/edge and confidence','conditional_implementation_repairs_used':0,'root_routes_only_after_seal':True,'browser_score':2})
report='''# TASK-0032 IWER desktop QA — FAIL

First failed Tier3: required native decoded stereo is absent. Classification recommendation **IMPLEMENTATION_ERROR** at the pinned SDK/server security-policy integration boundary. The SDK fetch failure is directly observed; CSP as its mechanism is a source-supported inference, not a captured browser violation. No further attempt, selection command or source repair occurred.

## Observed result and boundary

Owner manually enrolled in task tab882453092; redirect observed21:15:57.767UTC. QA navigated exact https://localhost:19444/participant/?dev=iwer before one Connect. Both approved catalog labels appeared. One Enter XR produced an IWER stereo session with two local panel views and “Using simulated input.” Both backgrounds remained black through21:18:35.783UTC: no native cockpit/highway imagery. This proves local simulated entry only, not decoded media, head/pinch interaction or Meta input.

Public browser console at21:16:34.391UTC records TypeError: Failed to fetch at cloudxr.js:1:500479, through getPlatformDetails → startAsync → connect. No XRView failure record appeared. Exact pinned SDK SHA c8849de91ffa06abddc282f64d2b406f6e27b135ac567d473b6397d3634b1a7a places that call at a default-method GET of an embedded data:image/avif;base64 URL, before stream-client creation. URL1343characters, SHA138c89cb6435e50728ccbd677bdb726557ec883c69060120239fe7de5c0ceef1. No HTTP endpoint/status applies to that data URL; the browser exposes only the fetch error, no specific CSP/network reason. Server tools/serve_xr_participant.py:238 sends connect-src 'self' plus configured endpoint, without data:. This mismatch supports a local SDK/CSP integration defect; it does not establish CloudXR runtime-version incompatibility. No vendor patch, new diagnostic request, network-origin expansion or browser setting change.

Native samples remain EMPTY/IDLE,time0,event0,XR/displayoff; journal contains its header only. No scenario selection, Prepare, START, RESET or ABORT executed. Explicit stop21:20:44.977UTC left370.2751395702362grant seconds, excluding absolute grant expiry. A single visible EXIT cleanup click produced no observed modal; no EXIT acceptance is claimed. Ordinary navigation to enrollment then disposed the local XR document through production pagehide. Owner tab remains open; no auth value, header or bootstrap secret read.

## Validation and preservation

Independent original read-only anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a,105 obligations and exact51-source repair05 checkpoint2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1 verified. Five offline phases PASS_REUSED through exact repository harness dependencies from fresh QA5:484Python/39JS and all four release commands. No redundant tests. New native public readiness/cleanup15 assertions PASS_CURRENT; production Connect and narrowly scoped local IWER entry PASS_CURRENT. Raw runtime/profile before-after facts retained without exclusions or byte-equality claims across changed profiles.

Source51, protected6777/preexisting1052/acceptedTask6raw1381/refs/index and all767 prior QA sealed files plus portable-probe12 remain unchanged. Original science/fixtures and all prior findings preserved. No source, vendor, policy or Git edits.

## Cleanup and required gaps

Kit3024 and parent14412 naturally exited0; parent HTTPS shutdown returned. All15 assertions passed, including sole editor-owned service, same-context viewport frame barrier, stopped timeline, unsaved stage close, writer/workers/subscription/claim release. Original scene hash22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 retained; no Kit Error/assertion/traceback. Identity-aware cleanup found no owned helpers or listeners19443/19444/49100; no process killed. Exact matching ephemeral control/interface/proof removed and approved D proof absent. Persistent TLS CA/cert/key/trust and owner processes untouched.

Strict first-failure prevents further testing. Actual decoded native stereo, simulated head-look/pinch selection and Prepare/START/completion/RESET/EXIT/ABORT/loss/reconnect, separate native Meta viewing, remaining native regression/compatibility/faults, Tier4 security/edges and final confidence are NOT_EXECUTED and block PASS. Browser score2/5 for the observed portion: enrollment, Connect and local panels work; required media fails. No physical headset, real eye/hand tracking or native media claim.

Evidence: meta/browser/media_failure.json and media_failure.jpg; entry_initial and connected receipts/images; sdk_failure_source.json and csp_source_boundary.json; complete logs/samples/journal; cleanup/runtime/helper/input receipts; phase_checkpoint_final.json. This observed QA outcome remains cumulative6, conditional repair unused0/1 when failure occurred. Root separately dispatched the reserved Research repair as cumulative7 while QA sealed this outcome; that routing does not alter this FAIL or authorize further QA in this run.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Explicit IWER desktop QA — Tier3 FAIL (2026-10-08, coordinated resume02)

Cumulative6 unchanged. Five exact offline PASS_REUSED, fresh native15/15 and actual
owner-enrolled Connect/local IWER stereo-panel entry PASS_CURRENT. First Tier3 failure:
no native decoded scene in either view; public SDK Failed to fetch21:16:34.391UTC at
getPlatformDetails local data: AVIF GET before stream creation. Server CSP line238
omits data: from connect-src. Recommend IMPLEMENTATION_ERROR from source-supported
SDK/CSP contract mismatch; exact CSP rejection was not exposed by browser tools.
No runtime-version incompatibility inferred. One entry, no selection/trial commands.
Grant370.275s remained at stop. Browser pagehide cleanup, then Kit3024/HTTPS14412 natural0;
owned processes/listeners/ephemeral credentials absent, no kills. Source51/protected
baseline/prior767 QA files/probe12 unchanged. Required decodedmedia/input/lifecycle,
separate native Meta, native remainder/Tier4/confidence NOT_EXECUTED block PASS.
New report/verdict/checkpoint/seal: qa_iwer_resume_20261008_02. Conditional repair0/1
was unused at failure; Root subsequently routed Research cumulative7 separately.
No further attempt or production edit by QA.

'''
assert '### Explicit IWER desktop QA — Tier3 FAIL' not in text
assert text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal)
print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
