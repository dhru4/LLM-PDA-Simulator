"""Read-only Git index validation; writes only a new packaging receipt."""
from pathlib import Path
import subprocess, hashlib, json, datetime
ROOT=Path('D:/ov/LLM-PDA-Simulator'); OUT=Path(__file__).resolve().parent
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)
paths=git('diff','--cached','--name-only','-z').decode().split('\0'); paths=[p for p in paths if p]
allowed_exact={'.gitattributes','docs/XR_META_SIMULATOR.md','docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md','tools/launch_kit1103.py','tools/launch_meta_xr_simulator.py','tests/test_kit1103_migration.py','tests/test_meta_xr_simulator.py','app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py','tools/usd_source_fingerprint.py','tests/test_usd_source_fingerprint.py'}
allowed_prefix=('app_exts/llmpda.xr.meta_simulator/','apps/kit1103/','docs/qa/evidence/TASK-0028/')
unexpected=[p for p in paths if p not in allowed_exact and not p.startswith(allowed_prefix)]
entries={}
for v in git('ls-files','--stage','-z').decode().split('\0'):
 if not v: continue
 meta,path=v.split('\t',1); mode,oid,stage=meta.split(); entries[path]=(mode,oid,stage)
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
rows=[]
for path in paths:
 mode,oid,stage=entries[path]
 assert stage=='0' and mode in ('100644','100755'), (path,mode,stage)
 proc.stdin.write((oid+'\n').encode()); proc.stdin.flush()
 hdr=proc.stdout.readline().decode().split(); assert hdr[1]=='blob'
 remaining=int(hdr[2]); blob=hashlib.sha256()
 while remaining:
  chunk=proc.stdout.read(min(1048576,remaining)); assert chunk
  blob.update(chunk); remaining-=len(chunk)
 assert proc.stdout.read(1)==b'\n'
 working=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
 rows.append({'path':path,'git_blob':oid,'staged_sha256':blob.hexdigest(),'working_sha256':working,'exact_bytes':blob.hexdigest()==working})
proc.stdin.close(); assert proc.wait()==0
assert paths==[p for p in git('diff','--cached','--name-only','-z').decode().split('\0') if p], 'Index path set changed during inspection'
mismatch=[r for r in rows if not r['exact_bytes']]
receipt={'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not unexpected and not mismatch else 'FAIL','scope':'Release packaging validation only: standard Task3-scoped -text attributes preserve frozen raw bytes; no tests/native execution or acceptance predicate changes.','staged_count':len(rows),'unexpected_paths':unexpected,'mismatches':mismatch,'rows':rows,'attributes_diff':git('diff','--cached','--','.gitattributes').decode(),'limits':['Receipt/helper created after staging are outside this inspected index snapshot; Root must stage them with exact bytes.','No commit/push by QA; prior verdict/history unchanged.']}
(OUT/'staged_packaging_verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:receipt[k] for k in ('status','staged_count','unexpected_paths','mismatches')}))
assert receipt['status']=='PASS'
