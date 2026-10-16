"""Detached whole-text value differences only; no native imports or controls."""
import difflib
import hashlib
import json
from pathlib import Path

BASE=Path(__file__).resolve().parent
RUN=BASE/'idle_navigation_diagnostic_3/runs/20261004T045557639395Z-cfb746352e384e5fbffe29e18813807d'
OUT=BASE/'diag3_source_value_review'
OUT.mkdir(exist_ok=False)
state=json.loads((RUN/'native_evidence.json').read_text(encoding='utf-8'))
records={r['label']:r for r in state['public_control_records']}
def read(label):
    row=records[label];path=RUN/row['artifact']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    return json.loads(path.read_text(encoding='utf-8'))
reuse=json.loads((BASE/'idle_navigation_diagnostic_3/reference_reuse_receipt.json').read_text(encoding='utf-8'))
captures={}
for name in ('reference_prepared','reference_running'):
    row=reuse[name];path=Path(row['path']);assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    captures[name]=json.loads(path.read_text(encoding='utf-8'))
captures['xr_prepared']=read('xr_source_prepared')
captures['xr_running']=read('xr_source_running_end')
results={}
for label,before,after in (('reference_motion','reference_prepared','reference_running'),('xr_motion','xr_prepared','xr_running'),('prepared_identity','reference_prepared','xr_prepared')):
    a,b=captures[before],captures[after]
    assert set(a['texts'])==set(b['texts'])
    chunks=[]
    for layer in a['texts']:
        chunks.extend(difflib.unified_diff(a['texts'][layer].splitlines(True),b['texts'][layer].splitlines(True),fromfile=before+'/'+layer,tofile=after+'/'+layer,n=3))
    target=OUT/(label+'.diff');target.write_text(''.join(chunks),encoding='utf-8')
    results[label]={'path':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size,
        'changed_values':[line.rstrip() for line in chunks if line.startswith(('+','-')) and not line.startswith(('+++','---'))]}
(OUT/'detached_diff_receipt.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
