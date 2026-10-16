"""Import-only exact approved six-path diagnostic delta; no historical main execution."""
from pathlib import Path
import importlib.util
E=Path(__file__).resolve().parents[2]
ROOT=E.parents[3]
spec=importlib.util.spec_from_file_location('_historical_qa_snapshot',E/'qa_cycle_17/source_expectations_v17.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
sha=base.sha;read=base.read;facts=base.facts;preservation=base.preservation
WS=base.WS;PYTHON=base.PYTHON;NODE=base.NODE
ANCHOR=base.ANCHOR;EXPECTED=base.EXPECTED;WARNING_ANCHOR=base.WARNING_ANCHOR;WARNING_EXPECTED=base.WARNING_EXPECTED
CP='implementation/repair_17/sdk_factory_diagnostic/checkpoint-after.json'
CPHASH='b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8'
APPROVAL='orchestrator/reentry_diagnostic_hash_expectation_approval_20261011.json'
AHASH='a163c6d2e139ba3d537952d34f8dd5f0d8a16c44aa8897abfb305e15de8bb3f6'
DELTA={'clients/xr_participant/app.js': '926b01f50c6634c75c7b9ce6585999252d7d61a12d0701eee65eb68fa1730cfe', 'clients/xr_participant/media.js': 'fccb2e16a96bab448783ef30bbadf4a80a58b81257c8143f748dd51f3f1393c5', 'clients/xr_participant/tests/app.test.mjs': 'c7ac0291e23ba48afed571a4fa8396143a7d7fc5fd6fb9713c878e513ce9cf7d', 'clients/xr_participant/tests/media.test.mjs': 'e70a1dce72427fe146c268954ff5b7055f2b49d0fc5f8a5926fd10148e7eaaca', 'clients/xr_participant/tests/security.test.mjs': 'e65d6a952948a0a71352d7f1d17a9632faa2c5eec4a70ceafd69d08b84732393', 'tests/test_xr_interface_composition.py': 'c0f865c1a93a137d20403567ccfbd642b551a9181cb05a76d6342151af0e7121'}
CHECKPOINT=E/CP
CHECKPOINT_SHA=CPHASH
def snapshot():
 assert sha(E/APPROVAL)==AHASH
 assert sha(base.CHECKPOINT)==base.CHECKPOINT_SHA
 assert sha(CHECKPOINT)==CHECKPOINT_SHA
 old=read(base.CHECKPOINT)['files'];new=read(CHECKPOINT)['files']
 assert len(old)==len(new)==54 and set(old)==set(new)
 assert {p:new[p]['sha256'] for p in old if old[p]['sha256']!=new[p]['sha256']}==DELTA
 assert read(E/APPROVAL)['literal_overrides']=={p:h for p,h in DELTA.items() if p.startswith('clients/')}
 current={p:sha(ROOT/p) for p in new}
 return {'count':54,'sha256':current,'mismatches':[p for p in new if current[p]!=new[p]['sha256']], 'approved_delta':DELTA,'unchanged':48,'checkpoint_sha256':CHECKPOINT_SHA}
