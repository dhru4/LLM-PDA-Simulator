"""Approved local zero-trial launcher setup; no certificate/trust changes."""
from pathlib import Path
import hashlib
import json
import secrets
import time
import uuid

root = Path('D:/ov/LLM-PDA-Simulator')
private = Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task8')
old = Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
assert private.is_dir() and not private.resolve().is_relative_to(root)
fixture = root/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
expected = {fixture: '4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2',
            root/'conditions/fixed_visual_only.json': '6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94',
            root/'conditions/no_warning_control.json': '69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089'}
assert all(hashlib.sha256(p.read_bytes()).hexdigest() == h for p,h in expected.items())
identifier = uuid.uuid4().hex[:12]
catalog = []
for number,(bundle,label,name) in enumerate([('visual','Visual warning diagnostic','fixed_visual_only.json'),('control','No warning diagnostic','no_warning_control.json')],1):
    condition = json.loads((root/'conditions'/name).read_text())
    catalog.append(dict(id=bundle,label=label,scenario=json.loads(fixture.read_text()),condition=condition,
        runtime_mode='VALIDATION',warning_execution_mode='PREPARED',
        context=dict(participant_id='QA32_PRIVATE_'+identifier,session_id='browser_'+bundle,trial_number=number,condition_id=condition['condition_id']),
        warning_acknowledged=True))
origin='https://localhost:19444'
control=dict(protocol_version=4,address='127.0.0.1',port=19443,authority='localhost:19443',origins=[origin],
    certificate=str(private/'xr-demo-lan.pem'),private_key=str(private/'xr-demo-lan-key.pem'),client_id='task32-browser',
    permissions=['status','catalog','select','PREPARE','START','RESET','ABORT'],grant=secrets.token_urlsafe(32),
    grant_expires_at=time.time()+900,catalog=catalog,lan_approved=False)
interface=dict(address='127.0.0.1',port=19444,authority='localhost:19444',origin=origin,
    certificate=control['certificate'],private_key=control['private_key'],control_config=str(private/'local-control.template.json'),
    enrollment_proof=secrets.token_urlsafe(32),development_enabled=True,
    media=dict(perEyeWidth=1024,perEyeHeight=1024,deviceFrameRate=60,maxStreamingBitrateKbps=50000),lan_approved=False)
runs=private/'runs'
runs.mkdir(exist_ok=False)
profile=dict(schema='llmpda_xr_demo_launcher_v1',repo_root=str(root),
    kit_root='D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release',
    interface_template=str(private/'lan-interface.template.json'),run_root=str(runs),
    websockets_path='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',
    ca_certificate=str(old/'ca/rootCA.pem'),startup_timeout_seconds=300,shutdown_timeout_seconds=60,credential_seconds=900)
local_profile=dict(profile,interface_template=str(private/'local-interface.template.json'))
lan_origin='https://10.31.60.196:19444'
lan_control=dict(control,address='0.0.0.0',authority='10.31.60.196:19443',origins=[lan_origin],lan_approved=True)
lan_interface=dict(interface,address='0.0.0.0',authority='10.31.60.196:19444',origin=lan_origin,lan_approved=True,
                   control_config=str(private/'lan-control.template.json'))
for name,value in [('local-control.template.json',control),('local-interface.template.json',interface),
                   ('lan-control.template.json',lan_control),('lan-interface.template.json',lan_interface),
                   ('qa-local.profile.json',local_profile),('launcher.profile.json',profile)]:
    with (private/name).open('x',encoding='utf-8') as stream:
        stream.write(json.dumps(value,indent=2)+'\n')
print(json.dumps(dict(profile=str(private/'launcher.profile.json'),local_qa_profile=str(private/'qa-local.profile.json'),
    lan_origin=lan_origin,quest_trust_required=True,approved_catalog_entries=len(catalog),credentials_external=True,templates_overwritten=False)))
