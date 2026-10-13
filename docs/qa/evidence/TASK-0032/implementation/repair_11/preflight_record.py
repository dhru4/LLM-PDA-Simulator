"""Read-only provenance checks; records the frozen probe review without execution."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
research=ROOT/'docs/qa/evidence/TASK-0032/research/repair_11'
pins={'settings-contract-probe.py':'5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8',
      'settings-contract-design.md':'918a53e91fb9ce0755aac41a0dff5698603dbd29994d2819e70f07484038bdf2'}
for name,expected in pins.items():assert hashlib.sha256((research/name).read_bytes()).hexdigest()==expected,name
prior=OUT.parent/'repair_10/timing_repair/checkpoint-after.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
files=json.loads(prior.read_text(encoding='utf-8'))['files']
for name,expected in files.items():
    data=(ROOT/name).read_bytes();assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_10'
seal=qa/'sealed_hashes.json'
assert hashlib.sha256(seal.read_bytes()).hexdigest()=='d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
entries=json.loads(seal.read_text(encoding='utf-8'))
for name,expected in entries.items():assert hashlib.sha256((qa/name).read_bytes()).hexdigest()==expected,name
receipt=dict(disposition='PREFLIGHT_CONFLICT_NOT_EXECUTED',probe_launches=0,frozen_hashes=pins,
    source_files_unchanged=len(files),qa10_sealed_files_unchanged=len(entries),
    conflict='Row failure after borrowed Item acquisition can reach prefix destruction without clearing the Item reference.',
    proposed_action='Research should freeze a corrected release-in-finally probe; Root reviews/reapproves before the single permitted execution.')
(OUT/'preflight-01.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
report='''# Cycle11 frozen probe preflight — not executed

PREFLIGHT_CONFLICT_NOT_EXECUTED. Zero Kit/probe launches, no settings/scene/runtime
mutation, no production/test/vendor/authority or frozen-script edits.

The approved recipe requires release of borrowed Items before deleting the owned
prefix. In the frozen script, item=None occurs only after all row inspection and
optional serialization succeed. An exception in get_item_type, array inspection or
serialization after item acquisition enters the outer finally while item still
references the borrowed object; settings.destroy_item(PREFIX) then runs first.
This is a static failure-path contract conflict, not an observed Carb failure or
claim about the historical settings/cleanup cause. The ordinary success path clears
the reference; the exception path lacks equivalent release.

Proposed narrow plan: Research freezes a corrected probe with borrowed Item release
in per-row finally (also initialized before acquisition), preserving every approved
case, API, prefix, limit and recipe. Root reviews the new hash before authorizing the
one permitted execution. No automatic edit, launch or retry by Implementation.

All51 source hashes match timing checkpoint9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c.
All77 QA10 seal entries and both frozen Research hashes match; preflight-01.json
records exact pins. Runtime-selection/protected process receipts are not execution
receipts and were not claimed; this stop occurred before launch preparation.
'''
(OUT/'preflight-report-01.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=b'''### Cycle11 frozen diagnostic preflight stopped before launch - 2026-10-08

PREFLIGHT_CONFLICT_NOT_EXECUTED. The frozen probe's borrowed Item is cleared only
on successful row completion; inspection/serialization exceptions can reach owned
prefix deletion while that borrowed Item remains referenced. This conflicts with
the approved release-before-destroy requirement. Static finding only, no observed
Carb/runtime failure or historical cause claim. Zero launches; frozen script unchanged.
All51 sources, all77 QA10 sealed files and approved Research hashes verified exact.
Proposed narrow Research correction: per-row finally releases the borrowed Item,
then Root freezes/reapproves its new hash before the single allowed execution.
Evidence implementation/repair_11/preflight-01.json and preflight-report-01.md.
No production/test/vendor/authority/Git or runtime/scene/settings action; stopped for Root.

'''
assert b'### Cycle11 frozen diagnostic preflight stopped before launch' not in before
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
(OUT/'manifest-append-receipt-01.json').write_text(json.dumps(dict(before_sha256=hashlib.sha256(before).hexdigest(),
    after_sha256=hashlib.sha256(after).hexdigest(),only_section9_appended=True,
    prefix_before_section9_unchanged=after[:start]==before[:start],suffix_from_section10_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:]),indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
