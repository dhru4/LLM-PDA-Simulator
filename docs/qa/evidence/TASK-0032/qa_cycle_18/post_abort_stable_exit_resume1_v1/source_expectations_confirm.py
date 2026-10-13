"""Root literal three-path developer pose delta; prior54 remains immutable."""
import importlib.util
from pathlib import Path
E=Path(__file__).resolve().parents[2];ROOT=E.parents[3]
spec=importlib.util.spec_from_file_location('_restore_expectations',E/'qa_cycle_18/deleted_program_reentry_v1/source_expectations_restore.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
sha=prior.sha;read=prior.read;facts=prior.facts;preservation=prior.preservation
WS=prior.WS;PYTHON=prior.PYTHON;NODE=prior.NODE;ANCHOR=prior.ANCHOR;EXPECTED=prior.EXPECTED;WARNING_ANCHOR=prior.WARNING_ANCHOR;WARNING_EXPECTED=prior.WARNING_EXPECTED
CHECKPOINT=E/'implementation/repair_18/post_abort_confirm/checkpoint-after.json'
CHECKPOINT_SHA='2f2fc7f7c511a63feda1d0512849da39d1e387496ef23be646806c74de7b2d89'
APPROVAL=E/'orchestrator/post_abort_confirm_hash_expectation_approval_20261011.json'
APPROVAL_SHA='d4b7c218617a31dc909db7219d1589f6b6788573cd6afa8e8129ec426a66aeaf'
DELTA={'clients/xr_participant/interaction.js':'c0ce9e2a674d784f5c97c5382b1385c95a9e4c663632230a8a27f0f436f75911','clients/xr_participant/tests/input.test.mjs':'bbf4116d6beba8de1b15d0dbb1f96c133a8ed6fdd9a760915d310a506b80cbe0','tests/test_xr_interface_composition.py':'1e501627b9f65a0ed44c4d33a3ba5f59baf772129fe819deb10fbea0fb619095'}
def snapshot():
 assert sha(CHECKPOINT)==CHECKPOINT_SHA and sha(APPROVAL)==APPROVAL_SHA
 assert sha(prior.CHECKPOINT)==prior.CHECKPOINT_SHA
 old=read(prior.CHECKPOINT)['files'];new=read(CHECKPOINT)['files'];assert len(new)==54 and set(old)==set(new)
 assert {p:new[p]['sha256'] for p in new if new[p]['sha256']!=old[p]['sha256']}==DELTA
 assert read(APPROVAL)['literal_override_changes']=={p:h for p,h in DELTA.items() if p.startswith('clients/')}
 old_live=prior.snapshot();assert set(old_live['mismatches'])==set(DELTA)
 current={p:sha(ROOT/p) for p in new}
 return {'count':54,'sha256':current,'mismatches':[p for p in new if current[p]!=new[p]['sha256']],'approved_delta':DELTA,'unchanged':51,'checkpoint_sha256':CHECKPOINT_SHA}
