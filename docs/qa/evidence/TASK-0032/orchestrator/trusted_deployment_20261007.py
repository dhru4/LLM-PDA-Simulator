"""Owner-authorized local environment preparation; no production code changes."""
import hashlib, json, secrets, sys, time, uuid
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
PRIVATE=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
sys.path.insert(0,str(ROOT))
from tools.serve_xr_participant import load_config
fixture=ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
expected={fixture:'4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2',ROOT/'conditions/fixed_visual_only.json':'6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94',ROOT/'conditions/no_warning_control.json':'69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089'}
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in expected.items())
origin='https://localhost:19444'
catalog=[]
run=uuid.uuid4().hex[:12]
for number,(identifier,label,filename) in enumerate((('visual','Visual warning diagnostic','fixed_visual_only.json'),('control','No warning diagnostic','no_warning_control.json')),1):
    condition=json.loads((ROOT/'conditions'/filename).read_text())
    catalog.append(dict(id=identifier,label=label,scenario=json.loads(fixture.read_text()),condition=condition,runtime_mode='VALIDATION',warning_execution_mode='PREPARED',context=dict(participant_id='QA32_PRIVATE_'+run,session_id='browser_'+identifier,trial_number=number,condition_id=condition['condition_id']),warning_acknowledged=True))
control=dict(protocol_version=4,address='127.0.0.1',port=19443,authority='localhost:19443',origins=[origin],certificate=str(PRIVATE/'xr-demo.test.pem'),private_key=str(PRIVATE/'xr-demo.test-key.pem'),client_id='task32-browser',permissions=['status','catalog','select','PREPARE','START','RESET','ABORT'],grant=secrets.token_urlsafe(32),grant_expires_at=time.time()+900,catalog=catalog,lan_approved=False)
proof=secrets.token_urlsafe(32)
interface=dict(address='127.0.0.1',port=19444,authority='localhost:19444',origin=origin,certificate=control['certificate'],private_key=control['private_key'],control_config=str(PRIVATE/'control.json'),enrollment_proof=proof,development_enabled=True,media=dict(perEyeWidth=1024,perEyeHeight=1024,deviceFrameRate=60,maxStreamingBitrateKbps=50000),lan_approved=False)
for name,value in (('control.json',control),('interface.json',interface)):
    (PRIVATE/name).write_text(json.dumps(value),encoding='utf-8')
(PRIVATE/'enrollment-proof.txt').write_text(proof,encoding='utf-8')
load_config(PRIVATE/'interface.json')
print(json.dumps(dict(private_configuration_validated=True,origin=origin,wss='wss://localhost:19443',secrets_logged=False,keys_outside_repository=True)))
