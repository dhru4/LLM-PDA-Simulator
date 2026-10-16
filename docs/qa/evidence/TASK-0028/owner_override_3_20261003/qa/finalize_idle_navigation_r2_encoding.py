"""Preserve prepared bytes, correct one evidence-only writer label to ASCII."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import re

base=Path(__file__).resolve().parent
old=base/'idle_navigation_diagnostic_1'
new=base/'idle_navigation_diagnostic_2'
probe=new/'meta_visible_probe.py'
(new/'meta_visible_probe.prepared_encoding_predecessor.txt').write_bytes(probe.read_bytes())
text=probe.read_text(encoding='utf-8')
text,count=re.subn(r"'writer':'Pinned protected [^']+'", "'writer':'Pinned protected StudyService -> PlatformRuntime -> ScenarioManager -> EgoController.__init__83/_zero_controls102-118'",text)
assert count==1
probe.write_text(text,encoding='utf-8')
ast.parse(text)
delta=''.join(difflib.unified_diff((old/probe.name).read_text(encoding='utf-8').splitlines(True),text.splitlines(True),fromfile='diagnostic1/'+probe.name,tofile='diagnostic2/'+probe.name))
(new/(probe.name+'.diff')).write_text(delta,encoding='utf-8')
cp=new/'preparation_checkpoint.json'
data=json.loads(cp.read_text(encoding='utf-8'))
for row in data['files']:
    path=Path(row['path'])
    row['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
data['qa_encoding_correction']='One incidental writer-label encoding drift corrected to ASCII; predecessor bytes preserved; no source predicate/control change'
cp.write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'probe_sha256':hashlib.sha256(probe.read_bytes()).hexdigest(),'status':'AST_PASS_PREPARATION_ONLY'}))
