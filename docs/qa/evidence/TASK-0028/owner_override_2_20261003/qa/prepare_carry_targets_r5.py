"""File-only public Sdf target-node reader correction; prior runs immutable."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil
BASE=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa')
OLD=BASE/'carry_reconnect_4';NEW=BASE/'carry_reconnect_5';NEW.mkdir(exist_ok=False)
for p in OLD.iterdir():
    if p.is_file() and (p.suffix=='.py' or p.name=='public_binding_receipt.json') and not p.name.startswith('check_'):
        shutil.copyfile(p,NEW/p.name)
p=NEW/'moving_source_readonly.py';old=p.read_text(encoding='utf-8')
text=old.replace("            if spec is None:\n                raise ValueError('Public layer traversal returned missing spec: '+str(path))", """            if spec is None:
                # Public Traverse also reports target nodes which have no Python
                # SdfSpec handle. Retain the node and complete parent list opinion.
                if not path.IsTargetPath():
                    raise ValueError('Unknown missing public spec: '+str(path))
                parent=layer.GetObjectAtPath(path.GetParentPath())
                if parent is None:
                    raise ValueError('Target node lacks parent property spec: '+str(path))
                target_fields={key:parent.GetInfo(key) for key in parent.ListInfoKeys() if key in ('connectionPaths','targetPaths')}
                if not target_fields or not any(op.HasItem(path.targetPath) for op in target_fields.values()):
                    raise ValueError('Target node lacks exact authored parent membership: '+str(path))
                rows[str(path)+'|traversedTargetNode']={'type':'PublicTargetNodeWithoutPythonSpec',
                    'value':{'parent':str(path.GetParentPath()),'target':str(path.targetPath),
                             'authored_parent_fields':{key:plain(op) for key,op in target_fields.items()}}}
                return""")
p.write_text(text,encoding='utf-8')
(NEW/'moving_source_readonly.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile='used_r4',tofile='r5_public_target_node')),encoding='utf-8')
p=NEW/'meta_visible_probe.py';old=p.read_text(encoding='utf-8')
text=old.replace("        await carry.prepare(binding,ROOT,new_context(1),APP,emit)\n        ref_pre=", "        await carry.prepare(binding,ROOT,new_context(1),APP,emit)\n        before,before_texts=source(stage,'reference_prepared_paused');write('canonical_source_reference_prepared.json',{'facts':before,'texts':before_texts})\n        ref_pre=")
p.write_text(text,encoding='utf-8')
(NEW/'meta_visible_probe.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile='used_r4',tofile='r5_postprepare_canonical')),encoding='utf-8')
rows=[]
for p in NEW.glob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARED_NO_NATIVE_EXECUTION','syntax_only':True,'files':rows,'prior':'All r1/r2/r4 used files and failed unusedr3 retained','scope':'Exact Sdf public target-node collection plus previously approved full postprepare baseline'},indent=2))
(NEW/'sdf_public_api_provenance.json').write_text(json.dumps({'classification':'TEST_ERROR','prior_error':'Layer.Traverse target node has no Python SdfSpec from GetObjectAtPath','public_contracts':[
 {'url':'https://openusd.org/release/api/class_sdf_path.html','methods':['IsTargetPath','GetParentPath','GetTargetPath'], 'python_name_distinction':'C++ GetTargetPath exposed as targetPath Python property'},
 {'url':'https://raw.githubusercontent.com/PixarAnimationStudios/OpenUSD/v25.05/pxr/usd/sdf/wrapPath.cpp','lines':'248-251 targetPath;269 IsTargetPath;287 GetParentPath'},
 {'url':'https://raw.githubusercontent.com/PixarAnimationStudios/OpenUSD/v25.05/pxr/usd/sdf/pyListOp.h','lines':'75 public HasItem;80-107 list-op public Python properties and getters'}],
 'correction':'No silent skip: exact target-node path plus parent full connection/target opinion retained; missing unknown spec/parent/member remains error. Raw whole source serialization retained.',
 'version_note':'Primary v25.05 Python binding evidence; actual installed call evidence required. No native call during preparation.'},indent=2))
print(json.dumps({'status':'PREPARED_NO_EXECUTION','probe_sha256':hashlib.sha256((NEW/'meta_visible_probe.py').read_bytes()).hexdigest(),'source_reader_sha256':hashlib.sha256((NEW/'moving_source_readonly.py').read_bytes()).hexdigest()}))
