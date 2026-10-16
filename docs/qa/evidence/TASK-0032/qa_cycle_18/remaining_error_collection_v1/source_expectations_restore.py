"""Exact Root-supplied three-path restore delta on preserved diagnostic54."""
import importlib.util
from pathlib import Path
E=Path(__file__).resolve().parents[2];ROOT=E.parents[3]
spec=importlib.util.spec_from_file_location('_diagnostic_expectations',E/'qa_cycle_18/reentry_diagnostic_v2/source_expectations_diag.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
sha=prior.sha;read=prior.read;facts=prior.facts;preservation=prior.preservation
WS=prior.WS;PYTHON=prior.PYTHON;NODE=prior.NODE;ANCHOR=prior.ANCHOR;EXPECTED=prior.EXPECTED;WARNING_ANCHOR=prior.WARNING_ANCHOR;WARNING_EXPECTED=prior.WARNING_EXPECTED
CHECKPOINT=E/'implementation/repair_17/deleted_program_restore/checkpoint-after.json'
CHECKPOINT_SHA='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
APPROVAL=E/'orchestrator/deleted_program_hash_expectation_approval_20261011.json'
APPROVAL_SHA='b8797a5907b254dce9c2d83ca5b50ec0f676eb7ee26f1716164ad627bc243f76'
DELTA={'clients/xr_participant/panel.js':'e13a176fe6c13ad1e117aa28a8847301f0ee1a9f7e1cb900db023a6eb1bb01df','clients/xr_participant/tests/media.test.mjs':'0872b956a42378a8e1cf535aac608b47cccafe457f41b79f51d7b972ebbe7c5c','tests/test_xr_interface_composition.py':'022111d10e978af0ffb79030e17b333095004dfa9e36dd9f5557b5e12bb5b768'}
def snapshot():
 assert sha(prior.CHECKPOINT)==prior.CHECKPOINT_SHA and sha(CHECKPOINT)==CHECKPOINT_SHA and sha(APPROVAL)==APPROVAL_SHA
 assert sha(prior.base.CHECKPOINT)==prior.base.CHECKPOINT_SHA and sha(E/prior.APPROVAL)==prior.AHASH
 historic=read(prior.base.CHECKPOINT)['files'];old=read(prior.CHECKPOINT)['files'];new=read(CHECKPOINT)['files']
 assert len(new)==54 and set(new)==set(old)==set(historic)
 assert {p:old[p]['sha256'] for p in old if historic[p]['sha256']!=old[p]['sha256']}==prior.DELTA
 assert {p:new[p]['sha256'] for p in new if old[p]['sha256']!=new[p]['sha256']}==DELTA
 assert read(APPROVAL)['literal_override_changes']=={p:h for p,h in DELTA.items() if p.startswith('clients/')}
 current={p:sha(ROOT/p) for p in new}
 return {'count':54,'sha256':current,'mismatches':[p for p in new if current[p]!=new[p]['sha256']],'approved_delta':DELTA,'unchanged':51,'checkpoint_sha256':CHECKPOINT_SHA}
