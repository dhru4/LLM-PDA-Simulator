"""Preserve predecessor and apply Root-reviewed QA-only pose/anchor/budget guards."""
import ast,difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent/'head_observation_1'
p=HERE/'meta_visible_probe.py';old=p.read_text()
(HERE/'meta_visible_probe.pre_root_guards_r1.py').write_bytes(p.read_bytes())
new=old.replace("pose={'validity_flags':int(desc.validity_flags),'matrix':matrix,","pose={'validity_flags':int(desc.validity_flags),'matrix':matrix,'translation':plain(desc.pose_matrix.ExtractTranslation()),")
new=new.replace("values['head']['validity_flags']!=0","type(values['head']['validity_flags']) is int and (values['head']['validity_flags'] & 3)==3")
new=new.replace("            STATE['samples'].append(values)","            if len(STATE['samples'])>=120:break\n            STATE['samples'].append(values)")
new=new.replace("            phase_data[label]={'elapsed':", "            anchor=core.get_stage_anchor_prim_path()\n            transform=plain(core.get_physical_to_virtual_world_transform())\n            finite=transform is not None and len(transform)==4 and all(len(row)==4 and all(math.isfinite(float(x)) for x in row) for row in transform)\n            check('head_phase_driver_anchor_'+label,anchor=='/World/WizardVehicle1/Vehicle/DriverCamera',anchor)\n            check('head_phase_finite_physical_to_virtual_'+label,finite,transform)\n            values['public_anchor']={'path':anchor,'physical_to_virtual':transform,'finite':finite}\n            phase_data[label]={'elapsed':")
new=new.replace("                changed=current!=previous", "                if nextphase=='rotation':\n                    changed=[row[:3] for row in current[:3]]!=[row[:3] for row in previous[:3]]\n                    component='3x3 orientation vs baseline'\n                else:\n                    changed=values['head']['translation']!=phase_data['rotation']['native']['head']['translation']\n                    component='public Gf.Matrix4d.ExtractTranslation vs prior rotation phase'")
new=new.replace("'interpretation':'finite ordinary public device pose; input mode/view effect independently reviewed'", "'component':component,'current_translation':values['head']['translation'],'previous_phase_translation':phase_data['rotation']['native']['head']['translation'] if nextphase=='translation' else phase_data['baseline']['native']['head']['translation'],'interpretation':'finite ordinary public device pose; image/UI effect separately reviewed; USD world reads do not assert actual PhysX state'")
ast.parse(new)
assert new!=old and '(values[\'head\'][\'validity_flags\'] & 3)==3' in new and 'len(STATE[\'samples\'])>=120' in new
p.write_text(new,encoding='utf-8')
(HERE/'guard_correction_r2.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved_r1',tofile='head_probe_r2')),encoding='utf-8')
result={'classification':'QA_TEST_ERROR_PREPARATION_CORRECTION','native_executed':False,'prior_sha':hashlib.sha256(old.encode()).hexdigest(),'new_sha':hashlib.sha256(p.read_bytes()).hexdigest(),'ast':'PASS','guards':['pose flags&3==3','finite physical-to-virtual + exact DriverCamera anchor per phase','orientation vs baseline; public ExtractTranslation vs prior rotation','hard120 sample cap'],'pose_translation_authority':'installed XRCore xrinputdevice_class_wrapper.py:46/50 declares/constructs public Gf.Matrix4d; ExtractTranslation used by installed public xr USD layer wrapper and tests'}
(HERE/'guard_correction_r2.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
