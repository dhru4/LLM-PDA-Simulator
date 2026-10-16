import json,datetime
from pathlib import Path
from prepare import ROOT,OUT,sha,save
private=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7/control.json')
expiry=json.loads(private.read_text())['grant_expires_at']
stop=(OUT/'stop.json').stat().st_mtime
native=json.loads((OUT/'native_ready.json').read_text())
iso=lambda value:datetime.datetime.fromtimestamp(value,datetime.timezone.utc).isoformat()
save('browser_failure_analysis.json',{
 'result':'FAIL','first_failed_tier':3,'classification_recommendation':'UNKNOWN',
 'flow':['Owner manually enrolled; observed redirect /participant/','QA navigated authenticated /participant/?dev=iwer','One ordinary Connect click','Observed Connecting then Simulator unavailable with both real catalog labels and Enter XR enabled','Later observed Connection lost before owned stop marker','No Enter XR/select/PREPARE/START/retry executed'],
 'expected':'Ordinary authenticated Connect finishes without unavailable/disconnected failure; then proceed to required XR/media flow',
 'runtime':{'kit_pid':23140,'https_parent_pid':16316,'native_ready_utc':iso(native['utc']),'stop_marker_utc':iso(stop),'grant_expiry_utc':iso(expiry),'grant_remaining_at_stop_seconds':expiry-stop,'failure_observed_before_stop':True,'absolute_grant_not_expired_during_observed_connect_failure':stop<expiry,'exact_browser_failure_wallclock':'Not captured; ordering before stop is observed in tool sequence'},
 'private_config_matches_launch':sha(private)==json.loads((OUT/'private_config_fingerprints.json').read_text())['control.json'],
 'observed_native':'EMPTY/IDLE, time0, event_sequence0; no trial commands; later natural exit0 and clean owned resources',
 'browser_error_warn_console':[],
 'failure_ui_screenshot':'browser_connection_failure.jpg',
 'suspected_location':{'file':'clients/xr_participant/app.js','sha256':sha(ROOT/'clients/xr_participant/app.js'),'lines':[7,8,27,30,31,32,116,117],'facts':'Connect successfully displayed catalog entries. app.connect calls load, stopPolling, then the stored setTimer as an object method. Catch suppresses the exception and maps it to Simulator unavailable. This is a candidate location, not an observed exception or demonstrated browser API violation.'},
 'later_disconnect_source':{'file':'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py','sha256':sha(ROOT/'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py'),'lines':[179,180,181,182,183,184,185,186,187,188,189,190],'facts':'Existing WSS loop has a30s idle receive bound and separate session validity checks. No native close reason/frame trace was captured; do not claim exact close cause.'},
 'diagnostic_limitations':['Production catch discards exception; no error/warn log or retained stack available','Read-only host Playwright evaluation exposes DOM scope; requested performance.timeOrigin was unavailable, diagnostic TypeError is not a production failure','No timer invocation/reproduction, browser retry, private closure access, source patch or hidden input injection performed','Exact initial exception and later close cause remain unproven'],
 'owner_added_meta_visual_selection':'NOT_EXECUTED: installed Meta OpenXR Simulator UI/selection path newly requested; preserve separately from browser IWER and no physical hardware substitution',
 'remaining_required':'Browser XR/IWER/native decoded stereo, Meta visual UI/selection, remaining original fullnative/edge/security/fault/quarantine/lifecycle/confidence',
 'secrets_in_evidence':False
})
assert stop<expiry
print(json.dumps({'grant_remaining_at_stop_seconds':expiry-stop,'classification':'UNKNOWN','private_config_matches_launch':sha(private)==json.loads((OUT/'private_config_fingerprints.json').read_text())['control.json']}))
