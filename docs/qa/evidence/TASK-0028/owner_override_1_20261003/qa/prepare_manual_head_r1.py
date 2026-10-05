"""New bounded manual-session QA helper; preserves all automated predecessors."""
import ast,difflib,hashlib,json
from pathlib import Path
QA=Path(__file__).resolve().parent
OLD=QA/'head_observation_1';NEW=QA/'manual_head_observation_1'
NEW.mkdir(exist_ok=False)
for name in ('collector.py','graph_readonly.py','callback_snapshot.py','collect_identity.py','collect_layer.py'):(NEW/name).write_bytes((OLD/name).read_bytes())
old=(OLD/'meta_visible_probe.py').read_text()
new=old.replace("'bound_seconds':120","'bound_seconds':300").replace('activation<110','activation<280').replace('activation>=110','activation>=280').replace('activation<100','activation<270').replace('>=120:break','>=300:break').replace("'active_end_elapsed']>120","'active_end_elapsed']>300").replace("'bounded_active120'","'bounded_active300'").replace("120-(time.monotonic()-activation)","300-(time.monotonic()-activation)")
new=new.replace("phases=[];next_sample=activation;phase_data={};ready=None","phases=[];next_sample=activation;phase_data={};ready=None;ack_seen={}")
new=new.replace("                check('actual_public_head_pose_changed_'+nextphase,changed,", "                if nextphase not in ack_seen:ack_seen[nextphase]=time.monotonic()\n                if not changed and time.monotonic()-ack_seen[nextphase]<10:\n                    STATE.setdefault('post_ack_wait',[]).append({'phase':nextphase,'seconds':time.monotonic()-ack_seen[nextphase],'head':values['head'],'utc':utc()})\n                    next_sample=now+1.0\n                    continue\n                check('actual_public_head_pose_changed_'+nextphase,changed,")
(NEW/'meta_visible_probe.py').write_text(new,encoding='utf-8')
oldwrapper=(OLD/'run_meta_visible.py').read_text()
wrapper=oldwrapper.replace("==3308","==20940").replace("startswith('2026-10-02T21:16:22')","== '2026-10-03T18:21:26.8961200-07:00'").replace('-start<240','-start<420')
# No executable-path weakening: strict old path requirement deliberately remains.
(NEW/'run_meta_visible.py').write_text(wrapper,encoding='utf-8')
for label,before,after in [('probe',old,new),('wrapper',oldwrapper,wrapper)]:
    ast.parse(after);(NEW/(label+'.diff')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='preserved_automated_'+label,tofile='manual_'+label)),encoding='utf-8')
result={'no_launch':True,'ast':'PASS','owner_process_id':20940,'owner_birth':'2026-10-03T18:21:26.8961200-07:00','executable_proof':'PENDING: CIM and Get-Process Path/MainModule returned null; strict path requirement unchanged','probe_sha':hashlib.sha256((NEW/'meta_visible_probe.py').read_bytes()).hexdigest(),'wrapper_sha':hashlib.sha256((NEW/'run_meta_visible.py').read_bytes()).hexdigest(),'changes':['new owner identity, strict exe unchanged','300s observation/270phase admission/280stop/420wrapper','10s bounded postack pose wait, samplecap300'],'frozen_candidate_unchanged':True}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
