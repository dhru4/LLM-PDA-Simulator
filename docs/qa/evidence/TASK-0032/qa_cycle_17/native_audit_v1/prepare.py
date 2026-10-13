"""Freeze approved N2B two-process scope; no runtime or credentials."""
import ast,json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True;H=Path(__file__).resolve().parent;R=H.parents[5];sys.path.insert(0,str(H))
import supervisor as s
sha=s.s.sha;read=s.s.read
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
prior=read(H.parent/'native_security_v1/recipe.json');pins=dict(prior['static_pins'])
for name,value in pins.items():assert sha(Path(name) if Path(name).is_absolute() else R/name)==value,name
for name in ['extension/llm_pda.simulator/llm_pda_simulator/warning_preparation.py','extension/llm_pda.simulator/llm_pda_simulator/paths.py','docs/qa/evidence/TASK-0032/orchestrator/qa_scope_r1.md','docs/qa/evidence/TASK-0032/qa_cycle_17/N2B_scope_preparation.json']:pins[name]=sha(R/name)
assert pins['docs/qa/evidence/TASK-0032/qa_cycle_17/N2B_scope_preparation.json']=='5725f2243559f340652e1ba9ebaa4f9087679dacb63458b4aa171b423eefe7ac'
assert len(s.s.source_facts())==54
profiles=s.profiles();assert profiles['xr']['raw_sha256']=='69fb67e5e4e0dd40e00d144d37c6792937c835944f359e1ada9144c56e89e332';assert profiles['desktop']['raw_sha256']=='32068b7fecc386cd2062fc5f89de525da2825adc24c037712477a82f213d6e9a'
assert all(not value['present'] and value['valid_type'] for profile in profiles.values() for value in profile['allowlisted_settings'].values())
for name in ['support.py','publication.py','publication.mjs','app_identity.py']:assert sha(H/name)==sha(H.parent/'native_security_v1'/name)
for path in H.glob('*.py'):ast.parse(path.read_text(encoding='utf-8-sig'))
syntax=subprocess.run([str(s.NODE),'--check',str(H/'client.mjs')],capture_output=True,text=True);assert syntax.returncode==0
assert 'Ran 3 tests' in (H/'fault_gate_tests.log').read_text() and '\nOK' in (H/'fault_gate_tests.log').read_text()
checks={'python_syntax':'PASS','node_syntax_exit':syntax.returncode,'fault_gate_tests':3,'fault_gate_result':'PASS','ipc_app_identity':'PASS_REUSED_EXACT_N1_N2A','source54_exact':True,'runtime_launched':False,'credentials_minted':0};save('preparation_checks.json',checks)
recipe={'schema':'task32_native_audit_N2B_v1','status':'FROZEN_PENDING_ROOT_ADMISSION_PER_PROCESS','regular_production_count':16,'source_checkpoint_sha256':s.s.CHECKPOINT_SHA,'static_pins':pins,'initial_profile_facts':profiles,
 'proposed_outputs':{'pre':'docs/qa/evidence/TASK-0032/qa_cycle_17_native_audit_pre_v1','post':'docs/qa/evidence/TASK-0032/qa_cycle_17_native_audit_post_v1'},
 'launch':'Same accepted desktop launcher/inventories/temporary verified TLS as N1/N2A. Initial managed gateway normal startup then actual disable/release; retained public GatewayOwner class creates exactly one separately labelled QA composition with original editor accessor/post-update callback and admitted CommandAudit.for_tests(schema=SCHEMA_V2,fsync=FsyncFault). No monkeypatch or fake service. --mode pre or post, exact Root admission required per process.',
 'profile_admission':'Pre uses current exact initial profile facts. Post must use independently read current profile and fresh Root admission.profile_facts equality; first-run drift is neither restored nor excluded and no native result reuse is inferred. No helper/source change required merely for explicitly admitted current-profile fact.',
 'bounds':{'process_seconds':360,'work_seconds':240,'client_seconds':150,'cleanup_reserve_seconds':120,'local_action_seconds':25,'intent_gate_seconds':1,'read_only_prepare_settle_seconds':10,'render_barrier_seconds':30,'original_shutdown_seconds':5,'max_trials':0,'max_prepare_per_process':1},
 'pre':{'rows':['R23'],'frozen_ids':['T32-066','T32-068'],'fault':'Original real header fsync succeeds; only intent fsync call2 waits for native no-preparation snapshot, then raises controlled OSError. One remote PREPARE receipt must acceptedfalse/auditfailed; authoritative preparation/event/artifact unchanged. Subsequent fresh-session select/PREPARE actual sends must be correlated auditfailed or remotely closed unavailable, with unchanged state. Retain failed shutdown/quarantine truth and release resource handles; natural exit.'},
 'post':{'rows':['R23','R24'],'frozen_ids':['T32-069','T32-070'],'fault':'Original header and intent fsync succeed; outcome call3 raises controlled OSError. Remote PREPARE acceptedtrue/auditfailed plus real PREPARING/PREPARED source/artifact proves actual mutation; no immediate-READY assumption. No START/scientific trial. Latch survives subsequent actual requests and stage/new editor-service replacement. Public failed shutdown retains claim; actual managed re-enable creates no journal/listener/writer/mutation. Public core disable/re-enable must replace registered module and current public status/marker blocks new managed resources. A separate public diagnostic instance busy result is labelled distinct from the managed instance. No private _active, owner adoption or forced marker clear.'},
 'truth':'Intentionally failed journal shutdown is never clean PASS. Required PASS means expected failed/quarantined truth with all owned worker/socket/subscription resources released and natural process exit. Quarantine marker remains for process lifetime; process exit is not in-process recovery. PREPARE initiation/artifact facts do not prove START-specific fault behavior.',
 'clock':'Original actual server receive nanoseconds from retained failed work correlate to intent writer entry/release, only bounded safe metadata. No browser timestamp substitution, raw grants/auth messages or private exception contents are transmitted/logged.',
 'inputs':'Unchanged approved earlyTOR/no_warning config, unique synthetic context. Real selection is essential setup; only PREPARE fault action, no run/reset/audio/warning. Stage close unsaved. Exact sourceUSD and source54, all prior receipts preserved.',
 'reused':'Eight eligible offline phases, N1/N2A and previous scoped browser warning/native text/audio passes preserved. Current T32-067 cancellation/deadline/bounds matrices retained as offline proof, not repeated or relabelled native.',
 'cleanup':'Release gate, stop only owned Node child, actual managed gateway disable, independently attempt direct owner.shutdown preserving failure, assert sockets/workers/acceptor/subscription/writer absent, leave quarantine untouched, restore private child config/marker, timeline stop/3updates/samecontext2NEW_FRAME/unsavedclose, natural exit/identity inventory/credential cleanup. Preexisting Meta frontend/browser trust untouched.',
 'root_admission_required':True,'runtime_executed':False}
save('recipe.json',recipe)
names=['native.py','client.mjs','supervisor.py','support.py','publication.py','publication.mjs','app_identity.py','fault_gate.py','test_fault_gate.py','fault_gate_tests.log','prepare.py','preparation_checks.json','recipe.json']
save('freeze.json',{'schema':'task32_native_audit_N2B_freeze_v1','files':{name:sha(H/name) for name in names},'runtime_authorized':False})
print(json.dumps({'freeze':sha(H/'freeze.json'),'recipe':sha(H/'recipe.json'),'files':len(names),'pins':len(pins),'profiles':profiles}))
