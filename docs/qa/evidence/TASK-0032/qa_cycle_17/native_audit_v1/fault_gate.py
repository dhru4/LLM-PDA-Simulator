"""QA-only bounded original-fsync gate; injected solely through for_tests."""
import os,threading,time
class FsyncFault:
 def __init__(self,mode):
  if mode not in ('pre','post'):raise ValueError('mode')
  self.mode=mode;self.count=0;self.entered=threading.Event();self.release=threading.Event();self.events=[];self.timed_out=False
 def __call__(self,fd):
  self.count+=1;self.events.append({'call':self.count,'monotonic_ns':str(time.monotonic_ns()),'utc_ns':str(time.time_ns())})
  if self.count==2:
   self.entered.set()
   if not self.release.wait(1):self.timed_out=True;raise OSError('QA_GATE_TIMEOUT')
   self.events.append({'released_call':2,'monotonic_ns':str(time.monotonic_ns()),'utc_ns':str(time.time_ns())})
  if self.count==(2 if self.mode=='pre' else 3):raise OSError('QA_OPERATING_AUDIT_FSYNC')
  os.fsync(fd)
