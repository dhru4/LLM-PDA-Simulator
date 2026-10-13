"""Freeze only the missing N2A live facts; no runtime or credentials."""
import ast,json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;R=H.parents[5];sys.path.insert(0,str(H))
import supervisor as s
sha=s.s.sha;read=s.s.read
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
old=read(H.parent/'native_residuals_v4/recipe.json');pins=dict(old['static_pins'])
pins.pop('docs/qa/evidence/TASK-0030/qa_cycle_2/run_native_feature.py')
for name,value in pins.items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==value,name
assert len(s.s.source_facts())==54
profiles=s.profiles()
assert profiles['xr']['raw_sha256']=='69fb67e5e4e0dd40e00d144d37c6792937c835944f359e1ada9144c56e89e332'
assert profiles['desktop']['raw_sha256']=='b46c2744c97084d63e720b76746323455e757f797ad93954ff0ad075a2c3ee66'
assert all(not x['present'] and x['valid_type'] for p in profiles.values() for x in p['allowlisted_settings'].values())
for name in ('support.py','publication.py','publication.mjs','app_identity.py'):assert sha(H/name)==sha(H.parent/'native_residuals_v4'/name)
for path in H.glob('*.py'):ast.parse(path.read_text(encoding='utf-8-sig'))
result=subprocess.run([str(s.NODE),'--check',str(H/'client.mjs')],capture_output=True,text=True)
save('preparation_checks.json',{'python_syntax':'PASS','node_syntax_exit':result.returncode,'node_stdout':result.stdout,'node_stderr':result.stderr,'source54_exact':True,'ipc_publication':'PASS_REUSED_BYTE_EXACT_N1_V2','app_identity':'PASS_REUSED_BYTE_EXACT_N1_V3','runtime_launched':False,'credentials_minted':0})
assert result.returncode==0
recipe={'schema':'task32_native_security_N2A_v1','status':'FROZEN_PENDING_ROOT_ADMISSION','regular_production_count':16,'source_checkpoint_sha256':s.s.CHECKPOINT_SHA,'static_pins':pins,'profile_facts':profiles,'proposed_output':'docs/qa/evidence/TASK-0032/qa_cycle_17_native_security_v1',
 'launch':'Same accepted desktop launch_kit1103 build_command/inventory as passed N1 v4; enable only gateway v4 on existing editor-owned service. No participant/Meta/streaming/renderer. Current exact source54, private finite verified-TLS Node diagnostic adapter; no browser or persistent trust changes.',
 'bounds':{'process_seconds':360,'work_seconds':240,'client_seconds':180,'cleanup_reserve_seconds':120,'local_action_seconds':25,'socket_event_seconds':5,'render_frame_barrier_seconds':30,'trials':0,'world_commands':0,'managed_cycles':3},
 'cases':{'R22':'Live native Kit message-bus sentinel with local positive before/after controls. One verified-TLS authenticated malformed outer event bearing exact sentinel type must close; sentinel remains unchanged during network input. Service event sequence, timeline/logger/events/HMI and in-memory root unchanged.',
 'R16':'Actual stage close retires authenticated socket/session and closes original editor-owned service. Reopen same source and public ensure_existing_study_service; require distinct new service, exact current editor/host/stage identity, reconnect healthy empty projection and no autostart.',
 'R19_control_subset':'Three actual managed gateway disable/re-enable cycles while each client is connected. Public owner status, individual retained public owner resources, zero after shutdown then one writer/acceptor/subscription, fresh remote session/status, unchanged service sequence and no trial. Final disable/release before unsaved stage close.'},
 'remaining':'Browser/media/XR ownership cycles, TTL/overload/fault/quarantine and genuine post-mutation audit remain outside this phase. Offline security/bounds/fault receipts stay offline PASS_REUSED, never native claims. No warning/audio/renderer/readability replay.',
 'inputs':'Unchanged approved earlyTOR/no_warning catalog solely to compose existing configuration; never selected, prepared or run. Fresh synthetic context/private credentials from existing marker-checked helper after inventory. No participant data overwrite.',
 'cleanup':'Independent sentinel unsubscribe; managed gateway shutdown with public claim/writer/socket/worker/acceptor/subscription checks and journal preservation; child config/marker restoration; timeline stop, three updates, same-context two-frame barrier and unsaved stage close; natural exit; exact owned processes/listeners and external credentials removal. Existing Meta/frontend and persistent TLS untouched.',
 'public_contract_review':{'owner':'xr_audit_owner_status().owner is public data; retained GatewayOwner objects remain valid after IExt disable. Never read stale IExt or private singleton.', 'stage':'Host.observe catches closed service, marks UNAVAILABLE; dispatcher.invalidate retires generation; WssServer worker checks validity and closes. GatewayOwner update binds current public editor service after reopen.', 'client':'InterfaceClient.socket/sessionId are actual transport fields; inspect only safe closure/status booleans. No grant/wire/body logging. No local disconnected error counted as host response.', 'world':'Root string equality applies only zero-command hostile interval, not purposeful world changes; disk source exact throughout.', 'native_status':'Public RuntimeStatus.state.value lowercase empty and trial_status fields; source review preserves actual enum semantics.'},
 'root_admission_required':True,'runtime_executed':False}
save('recipe.json',recipe)
names=['native.py','client.mjs','supervisor.py','support.py','publication.py','publication.mjs','app_identity.py','prepare.py','preparation_checks.json','recipe.json']
save('freeze.json',{'schema':'task32_native_security_N2A_freeze_v1','files':{name:sha(H/name) for name in names},'runtime_authorized':False})
print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'files':len(names),'pins':len(pins),'profiles':profiles}))
