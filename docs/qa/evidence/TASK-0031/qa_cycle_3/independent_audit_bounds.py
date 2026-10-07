"""Independent offline real-journal limits; not native simulator evidence."""
import hashlib,importlib.util,inspect,json,os,sys,threading,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;OUT=HERE/('offline_bounds_'+uuid.uuid4().hex);OUT.mkdir()
source=ROOT/'extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py'
spec=importlib.util.spec_from_file_location('qa31_independent_real_audit',source)
module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
CommandAudit,CommandRecord,AuditBusy=module.CommandAudit,module.CommandRecord,module.AuditBusy
rows=[];journals=[]
def check(name,ok,observed=None):
 rows.append({'name':name,'passed':bool(ok),'observed':observed});(OUT/'results.json').write_text(json.dumps({'provenance':'OFFLINE real CommandAudit public test constructor, no Kit/service','checks':rows},indent=2));assert ok,(name,observed)
def wait(fn,seconds=5):
 deadline=time.monotonic()+seconds
 while time.monotonic()<deadline:
  value=fn()
  if value:return value
  time.sleep(.002)
 raise AssertionError('bounded_wait_timeout')
def outcome(j,n):return CommandRecord(j.status()['journal_id'],n,'outcome','a'*32,'START',f'{n:032x}',n+1,str(time.monotonic_ns()),str(time.time_ns()),False,'READY','not_ready')
def finish(j,t):return wait(lambda:(x if (x:=j.poll(t))!='pending' else None))
def start(label,**kwargs):
 j=CommandAudit.for_tests(OUT/label,**kwargs);journals.append(j);wait(lambda:j.status()['ready'] or j.status()['failed']);return j
try:
 signature=inspect.signature(CommandAudit.__init__);check('production_default_limits',signature.parameters['max_attempts'].default==1024 and signature.parameters['max_bytes'].default==4194304)
 j=start('attempt_limit',max_attempts=5000,max_bytes=8*1024*1024)
 for n in range(1,1025):check_name=None;assert finish(j,j.submit(outcome(j,n)))=='durable'
 status=j.status();check('clamps_attempts_to1024_and_closes_admission',status['attempts']==1024 and not status['capacity'],{k:v for k,v in status.items() if k!='path'})
 try:j.submit(outcome(j,1025));rejected=False
 except ValueError:rejected=True
 check('attempt1025_never_admitted',rejected);check('attempt_limit_writer_clean_close',j.close()=='clean' and not j.status()['writer_alive'])
 raw=Path(j.status()['path']).read_bytes();records=[json.loads(x) for x in raw.splitlines()];check('all1024_admitted_outcomes_retained',len(records)==1025 and [x['audit_sequence'] for x in records[1:]]==list(range(1,1025)))
 check('valid_record_space_stricter_than_file_ceiling',len(raw)<4194304 and max(map(len,raw.splitlines()))<=1024,{'actual_bytes':len(raw),'per_record_limit':1024,'max_valid_intent_outcome_bytes':1024*2*1024+len(raw.splitlines()[0])+1,'file_ceiling':4194304})
 for forbidden in ['participant_id','condition_id','grant','nonce','client_id','address','exception']:assert forbidden.encode() not in raw
 check('journal_exact_schema_redacted',all(set(x)==set(CommandRecord.__dataclass_fields__) for x in records[1:]))
 class Block:
  def __init__(self):self.count=0;self.entered=threading.Event();self.release=threading.Event()
  def __call__(self,fd):
   self.count+=1
   if self.count==2:
    self.entered.set()
    if not self.release.wait(3):raise OSError('QA_BOUNDED_FSYNC_WAIT')
   os.fsync(fd)
 control=Block();j=start('tickets',fsync=control);tickets=[j.submit(outcome(j,n)) for n in range(1,9)];wait(control.entered.is_set)
 try:j.submit(outcome(j,9));busy=False
 except AuditBusy:busy=True
 check('ticket9_rejected_and8_total_retained',busy and j.status()['pending_tickets']==8)
 begin=time.monotonic();closed=j.close(.01);check('blocked_writer_not_falsely_clean',closed=='failed' and j.status()['writer_alive'] and time.monotonic()-begin<.5)
 control.release.set();wait(lambda:not j.status()['writer_alive']);check('failed_close_stays_failed',j.close()=='failed' and j.status()['failed'] and j.status()['pending_tickets']<=8)
 small=start('file_limit',max_bytes=176);check('small_file_boundary_ready_or_failed',small.status()['ready'] or small.status()['failed'])
 if small.status()['ready']:check('file_limit_failed_ticket',finish(small,small.submit(outcome(small,1)))=='failed')
 check('file_limit_fails_closed_within_bound',small.close()=='failed' and Path(small.status()['path']).stat().st_size<=176,{'size':Path(small.status()['path']).stat().st_size,'diagnostic_max_bytes':176,'scope':'Scaled public test seam validates boundary failure; no physical disk exhaustion'})
 collision=OUT/'collision';collision.mkdir();canary=collision/('c'*32+'.ndjson');canary.write_bytes(b'INDEPENDENT-QA-NO-OVERWRITE');before=hashlib.sha256(canary.read_bytes()).hexdigest();ids=iter(['c'*32,'d'*32]);j=CommandAudit.for_tests(collision,id_factory=lambda:next(ids));journals.append(j);wait(lambda:j.status()['ready']);assert finish(j,j.submit(outcome(j,1)))=='durable';assert j.close()=='clean';check('exclusive_create_preserves_existing_file',hashlib.sha256(canary.read_bytes()).hexdigest()==before and Path(j.status()['path']).name=='d'*32+'.ndjson')
 exhausted=CommandAudit.for_tests(collision,id_factory=lambda:'c'*32);journals.append(exhausted);wait(lambda:exhausted.status()['failed']);check('collision_exhaustion_fails_without_overwrite',exhausted.close()=='failed' and hashlib.sha256(canary.read_bytes()).hexdigest()==before)
 check('all_offline_writers_stopped',all(not j.status()['writer_alive'] for j in journals));(OUT/'verdict.json').write_text(json.dumps({'result':'PASS','checks':len(rows),'provenance':'Offline real public journal; native integration separate'},indent=2));print(str(OUT))
finally:
 if 'control' in globals():control.release.set()
 for j in journals:j.close(5)
