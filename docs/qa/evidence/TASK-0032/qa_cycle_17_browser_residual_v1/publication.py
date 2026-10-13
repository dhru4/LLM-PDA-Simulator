"""QA IPC: final paths appear only after a complete same-directory write."""
import json,os,tempfile,time
from pathlib import Path
def publish(path,value):
 path=Path(path);fd,tmp=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as stream:json.dump(value,stream,indent=2,default=str);stream.write('\n');stream.flush();os.fsync(stream.fileno())
  deadline=time.monotonic()+.5
  while True:
   try:os.replace(tmp,path);break
   except PermissionError:
    if time.monotonic()>=deadline:raise
    time.sleep(.01)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
