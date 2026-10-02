from pathlib import Path
import hashlib,json
root=Path.cwd()
out=root/'docs/qa/evidence/TASK-0026/qa_cycle_0'
p=root/'docs/tasks/active/TASK-0026-task0-authority-reference.md'
original=p.read_bytes()
start=original.index(b'## 10. QA record')
end=original.index(b'## 11. Orchestrator routing decision',start)
section='''## 10. QA record

**QA Agent status:** Independent QA completed  
**QA cycle:** 0  
**Overall verdict:** PASS

### Automated/offline validation

All commands independently executed on 2026-10-02, Python 3.12 / Windows,
from `xr/task-01-app-foundation` at HEAD `ed505ed37ea917c95188d1f9576020e803150406`:

- Frozen Pre-QA gate: exit 0, `PRE_QA_READY`; external anchor canonical SHA-256
  `f6fbeba35393f3de915155767fbba206b8204030edd5506da5215a09ac04afb4`
  supplied independently by the Orchestrator; exact approval tuple and candidate-obligation equality verified.
- Memory validator: exit 0.
- `python -m unittest discover -s tests -p test_repository_memory.py -v`: exit 0, 30 tests.
- `python tools/validate_project.py`: exit 0; 42 modules, 8 scenarios, 5 conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: exit 0;
  required interface declarations verified using the documented USDA text fallback.
- `python -m unittest discover -s tests -v`: exit 0, 347 tests.
- `python tools/build_extension.py`: exit 0; normal direct-import v0.8.0 extension ZIP.
  Its SHA-256 is `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`;
  root layout verified and no XR application folder included.

### Omniverse/runtime environment

`NOT_EXECUTED` as inapplicable to this approved metadata-only repair.
No scene/application was launched; no Omniverse, XR, headset, or runtime PASS is claimed.
XR Task 1 remains separately subject to its own independently anchored readiness and QA gate.

### Regression tests

All 347 existing tests passed, including all 30 repository-memory tests.
No PASS checkpoint was reused. Candidate fingerprints were identical before and after QA.
Original TASK-0025 failed regression, diagnosis, and proposal evidence remained unchanged.

### Feature tests

AC-1 through AC-4 independently satisfied. Entire parsed catalog matches the frozen expected catalog
and the accepted baseline catalog with exactly the three authorized reference-field replacements.
The actual catalog Git diff has one added / one removed line. All other catalog fields, statuses,
source references, approval/history values, and authority flags are unchanged.
Current AGENTS.md bytes equal accepted Task 0 bytes; the commit/blob/SHA-256 match the approved tuple.
The cited Task control section is byte-identical before and after Task 0.
Protected memory code/tests, governance/policy, extension, scene, scenario, and condition paths have
empty diffs against accepted Task 0. No production/test/policy repairs were made by QA.

### Edge/adversarial tests

Existing memory drift, stale authority, malformed catalog, approval, and rejection tests executed
within the 30-test memory suite and full regression. Frozen whole-catalog equality and exact-delta
verification reject additional catalog changes. Anchor bytes were unchanged throughout QA.

### Evidence/logs

Full logs and command/exit/timestamp records: `docs/qa/evidence/TASK-0026/qa_cycle_0/`.
Machine-readable verdict: `summary.json`; independent scope/tuple proof: `independent_scope_proof.json`;
independent gate result: `pre_qa_independent.json`; actual catalog diff: `catalog.diff`;
current candidate fingerprints: `candidate_fingerprints_before.json` / `candidate_fingerprints_after.json`.

### Failure details

None.

### Failure classification recommendation

None; recommended route: Orchestrator records this metadata-only PASS, then separately supplies
TASK-0025 `PRE_QA_READY` and authorizes XR Task 1 QA when ready.

'''
newline=b'\r\n' if b'\r\n' in original else b'\n'
newsection=section.encode().replace(b'\n',newline)
new=original[:start]+newsection+original[end:]
p.write_bytes(new)
assert p.read_bytes()[:start]==original[:start]
assert p.read_bytes()[start+len(newsection):]==original[end:]
report='''PASS

TASK-0026 QA cycle 0 independently verified all four acceptance criteria. Canonical anchor digest,
exact approval tuple, frozen obligations, complete expected catalog, approved three-field-only delta,
accepted AGENTS.md bytes, unchanged cited Task control, protected paths, and stable candidate/anchor
fingerprints all passed. Independent Pre-QA, memory validation, 30 memory tests, project and USD
validation, all 347 tests, and normal extension packaging each exited 0.

Runtime: NOT_EXECUTED, inapplicable to this metadata-only repair. This result makes no Omniverse,
XR, hardware, or researcher-accepted release claim. XR Task 1 QA has not started.

Evidence: docs/qa/evidence/TASK-0026/qa_cycle_0/summary.json and full adjacent logs.
Recommended route: record metadata PASS, then separately authorize TASK-0025 QA with its PRE_QA_READY.
'''
(out/'qa_report.md').write_text(report,encoding='utf-8')
(out/'manifest_section10_edit_proof.json').write_text(json.dumps({'only_section_10_edited':True,'prefix_sha256':hashlib.sha256(original[:start]).hexdigest(),'suffix_sha256':hashlib.sha256(original[end:]).hexdigest(),'original_sha256':hashlib.sha256(original).hexdigest(),'updated_sha256':hashlib.sha256(new).hexdigest()},indent=2)+'\n',encoding='utf-8')
print('PASS; section 10 updated; all other manifest bytes preserved')
