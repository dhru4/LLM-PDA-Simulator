"""Root reviewed literal fixture handoff; no production or test mutation."""
import hashlib,json
from pathlib import Path
E=Path(__file__).resolve().parents[1];ROOT=E.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
prior=E/'implementation/repair_17/sdk_factory_diagnostic/checkpoint-after.json'
candidate=E/'implementation/repair_17/deleted_program_restore/checkpoint-two-files.json'
assert sha(prior)=='b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8'
assert sha(candidate)=='954ac6fdc8dc9f6cd9f0273b91a14672608bdf4871579ee8efd367e0615d0b1e'
delta={'clients/xr_participant/panel.js':'e13a176fe6c13ad1e117aa28a8847301f0ee1a9f7e1cb900db023a6eb1bb01df','clients/xr_participant/tests/media.test.mjs':'0872b956a42378a8e1cf535aac608b47cccafe457f41b79f51d7b972ebbe7c5c'}
old=read(prior)['files'];new=read(candidate)['files'];assert len(new)==54 and set(new)==set(old)
assert {p:f['sha256'] for p,f in new.items() if f['sha256']!=old[p]['sha256']}==delta
for p,f in new.items():assert sha(ROOT/p)==f['sha256'],p
previous=E/'orchestrator/reentry_diagnostic_hash_expectation_approval_20261011.json'
assert sha(previous)=='a163c6d2e139ba3d537952d34f8dd5f0d8a16c44aa8897abfb305e15de8bb3f6'
overrides=read(previous)['literal_overrides']|delta
assert len(overrides)==6
protected=read(E/'implementation/repair_14/checkpoint-after.json')['files']
assert set(overrides)<=set(protected)
value={'schema':'task32_root_deleted_program_hash_fixture_approval','date':'2026-10-11','design_sha256':'50cd9a1651e0aec49f8f6cc21ec93edb233094dcf6496c6969540231e010b8c7','prior_approval_sha256':sha(previous),'two_file_checkpoint_sha256':sha(candidate),'literal_override_changes':delta,'literal_overrides':overrides,'review':'Root read complete two-file diff. Only the savedprogram restoration guard plus six public-GL model cases changed; remaining52 source hashes identical. Live renderer cause is not claimed.','allowed_third_path':'tests/test_xr_interface_composition.py','restriction':'Exact literal media.test hash replacement and added panel.js override only; preserve all protected path enumeration, unrelated hashes, assertions, setting count17, emptyGUI and wire semantics. No candidate-derived expectation or weakening.','counter':{'regular_production_repairs':17,'increment':0}}
dest=E/'orchestrator/deleted_program_hash_expectation_approval_20261011.json';assert not dest.exists()
dest.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'approval':str(dest),'sha256':sha(dest),'verified_source_files':54,'unchanged':52}))
