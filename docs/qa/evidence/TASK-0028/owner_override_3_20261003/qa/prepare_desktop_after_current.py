"""File-only successor of approved desktop-after observer; no native launch."""
import ast, difflib, hashlib, json, shutil
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
QA=ROOT/'docs/qa/evidence/TASK-0028/owner_override_3_20261003/qa'
OLD=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/desktop_after_initial_view_1'
NEW=QA/'desktop_after_moving_anchor_1'
NEW.mkdir(exist_ok=False)
source=(OLD/'run_desktop_after.py').read_text(encoding='utf-8')
current=(QA/'moving_ego_acceptance_4/run_meta_visible.py').read_text(encoding='utf-8')
# Preserve desktop launch/control/probe; borrow current reviewed admission and ownership polling.
source=source.replace("tier1_path=HERE.parent/'candidate_initial_view_acceptance_1/tier1_initial_view_pin1_summary.json'","tier1_path=HERE.parent/'tier1_moving_anchor_summary.json'")
source=source.replace('==151','==161').replace("c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa","b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8")
source=source.replace('xr-task-03-initial-view-pin1-preqa-anchor.json','xr-task-03-moving-ego-anchor-override3-preqa-anchor.json')
source=source.replace('==3308','==27884').replace("owner[0]['CreationDate'].startswith('2026-10-02T21:16:22')","owner[0]['CreationDate']=='2026-10-03T18:34:44.0260680-07:00'")
start=current.index("    authority_path=HERE.parent.parent/'orchestrator/moving_anchor_authority.json'")
end=current.index('    expected_local=',start)
source=source.replace('    root_gate_sha256=hashlib.sha256(root_gate_path.read_bytes()).hexdigest()',current[start:end]+"    assert tier1['root_gate_sha256']==hashlib.sha256(root_gate_path.read_bytes()).hexdigest()\n    root_gate_sha256=hashlib.sha256(root_gate_path.read_bytes()).hexdigest()")
helper=current[current.index('def shutdown_sample('):current.index('def main():')]
source=source.replace('def main():',helper+'def main():')
source=source.replace('        start=time.monotonic();last_inventory=0;observed=set()','        start=time.monotonic();last_inventory=0;observed=set();quit_request=None;last_shutdown_sample=0\n        wrapper[\'owned_shutdown_samples\']=[]')
old_loop=source[source.index("            evidence_path=out/'native_evidence.json'"):source.index('            time.sleep(0.3)')]
new_loop=current[current.index("            marker=out/'app_quit_call_begin.json'"):current.index('            time.sleep(0.3)')]
new_loop=new_loop.replace("            marker=out/'app_quit_call_begin.json'\n            if quit_request is None and marker.exists():quit_request=json.loads(marker.read_text())","            evidence_path=out/'native_evidence.json'\n            if quit_request is None and evidence_path.exists():quit_request=json.loads(evidence_path.read_text()).get('app_quit_request')")
source=source.replace(old_loop,new_loop)
left=source.index('        rows=inventory()\n        identities_for_deadline=',source.index('        wrapper.update(has_exited='))
right=source.index("        write(out/'processes_after.json',rows)",left)
post=current[current.index("        if quit_request is None and (out/'app_quit_call_begin.json').exists()"):current.index('        try:\n            shared_after=shared_profiles()')]
post=post.replace("        if quit_request is None and (out/'app_quit_call_begin.json').exists():quit_request=json.loads((out/'app_quit_call_begin.json').read_text())","        if quit_request is None and (out/'native_evidence.json').exists():quit_request=json.loads((out/'native_evidence.json').read_text()).get('app_quit_request')")
source=source[:left]+post+source[right:]
probe=OLD/'desktop_smoke_probe_owner_r5.py'
assert hashlib.sha256(probe.read_bytes()).hexdigest()=='d6b4b2d260b9b89c618a0a44b78954a15104bc1fd651d18aa071e7aea161f489'
shutil.copyfile(probe,NEW/probe.name)
source=source.replace("    launcher.validate_receipt(KIT)","    assert hashlib.sha256((HERE/'desktop_smoke_probe_owner_r5.py').read_bytes()).hexdigest()=='d6b4b2d260b9b89c618a0a44b78954a15104bc1fd651d18aa071e7aea161f489'\n    launcher.validate_receipt(KIT)")
ast.parse(source)
(NEW/'run_desktop_after.py').write_text(source,encoding='utf-8',newline='')
(NEW/'run_desktop_after.diff').write_text(''.join(difflib.unified_diff((OLD/'run_desktop_after.py').read_text(encoding='utf-8').splitlines(True),source.splitlines(True),fromfile='prior approved desktop wrapper',tofile='current161 desktop wrapper')),encoding='utf-8')
receipt={'scope':'Existing normal desktop-after; unchanged play/stop/reopen/source/ISO presentation-only probe. Current161/source admission and reviewed chronological exact-birth concurrent30s owned observation only.', 'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (NEW/'run_desktop_after.py',NEW/probe.name)},'command':'Python312 -B '+str(NEW/'run_desktop_after.py')+' '+str(QA.parent/'orchestrator/pre_qa_moving_anchor_1.json'),'execution':'NOT_EXECUTED awaiting Root review'}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2))
