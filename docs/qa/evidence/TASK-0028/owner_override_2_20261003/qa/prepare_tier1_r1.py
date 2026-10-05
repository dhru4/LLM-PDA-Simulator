"""Mechanical file preparation of independently dispatched Tier1 entry."""
import difflib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('D:/ov/LLM-PDA-Simulator')
old=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/candidate_initial_view_acceptance_1/run_tier1_initial_view_pin1.py'
s=old.read_text(encoding='utf-8-sig')
s=s.replace('xr-task-03-initial-view-pin1-preqa-anchor.json','xr-task-03-scale-override2-preqa-anchor.json')
s=s.replace('c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa','91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5')
s=s.replace('owner_override_1_20261003/implementation/initial_view/pin_reconciliation/source_checkpoint.json','owner_override_2_20261003/implementation/metric_scale/source_checkpoint.json')
s=s.replace("checkpoint['unchanged_other_candidates']","checkpoint['unchanged_other_candidate_files']")
s=s.replace('initial_view_pin1','scale_override2').replace("==151","==154").replace('151/151','154/154').replace('Ran 383 tests','Ran 384 tests')
s=s.replace("'prior150_plus_pin_authority':True","'prior151_plus_scale_authority':True")
target=HERE/'run_tier1_scale_override2.py'
target.write_text(s,encoding='utf-8')
(HERE/'tier1_entry.diff').write_text(''.join(difflib.unified_diff(old.read_text(encoding='utf-8-sig').splitlines(True),s.splitlines(True),fromfile=str(old),tofile=str(target))),encoding='utf-8')
