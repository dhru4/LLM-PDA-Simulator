"""Prepare focused QA evidence only; no native/browser or credentials."""
from pathlib import Path
import sys,json,hashlib,shutil,difflib,subprocess,time,copy,os
sys.dont_write_bytecode=True
E=Path('docs/qa/evidence/TASK-0032').resolve();ROOT=E.parents[3]
OLD=E/'qa_cycle_18/deleted_program_reentry_resume1_v1';H=E/'qa_cycle_18/post_abort_confirm_v1';NAME='qa_cycle_18_post_abort_confirm_v1'
assert not H.exists();H.mkdir()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert sha(OLD/'freeze.json')=='dacc4fc2712d2cc89633c2147d1faced69407276eaa42df8e7eabf7fec6dc7c1'
assert all(sha(OLD/n)==h for n,h in read(OLD/'freeze.json')['files'].items())
recipe=read(OLD/'recipe.json')
for name in recipe['runtime_files']+['cleanup_steps.py','supervisor.py','running_exit.mjs','console_capture.mjs','diagnostic_schema.mjs']:
 shutil.copyfile(OLD/name,H/name)
utility='''"""Root literal three-path developer pose delta; prior54 remains immutable."""
import importlib.util
from pathlib import Path
E=Path(__file__).resolve().parents[2];ROOT=E.parents[3]
spec=importlib.util.spec_from_file_location('_restore_expectations',E/'qa_cycle_18/deleted_program_reentry_v1/source_expectations_restore.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
sha=prior.sha;read=prior.read;facts=prior.facts;preservation=prior.preservation
WS=prior.WS;PYTHON=prior.PYTHON;NODE=prior.NODE;ANCHOR=prior.ANCHOR;EXPECTED=prior.EXPECTED;WARNING_ANCHOR=prior.WARNING_ANCHOR;WARNING_EXPECTED=prior.WARNING_EXPECTED
CHECKPOINT=E/'implementation/repair_18/post_abort_confirm/checkpoint-after.json'
CHECKPOINT_SHA='2f2fc7f7c511a63feda1d0512849da39d1e387496ef23be646806c74de7b2d89'
APPROVAL=E/'orchestrator/post_abort_confirm_hash_expectation_approval_20261011.json'
APPROVAL_SHA='d4b7c218617a31dc909db7219d1589f6b6788573cd6afa8e8129ec426a66aeaf'
DELTA={'clients/xr_participant/interaction.js':'c0ce9e2a674d784f5c97c5382b1385c95a9e4c663632230a8a27f0f436f75911','clients/xr_participant/tests/input.test.mjs':'bbf4116d6beba8de1b15d0dbb1f96c133a8ed6fdd9a760915d310a506b80cbe0','tests/test_xr_interface_composition.py':'1e501627b9f65a0ed44c4d33a3ba5f59baf772129fe819deb10fbea0fb619095'}
def snapshot():
 assert sha(CHECKPOINT)==CHECKPOINT_SHA and sha(APPROVAL)==APPROVAL_SHA
 assert sha(prior.CHECKPOINT)==prior.CHECKPOINT_SHA
 old=read(prior.CHECKPOINT)['files'];new=read(CHECKPOINT)['files'];assert len(new)==54 and set(old)==set(new)
 assert {p:new[p]['sha256'] for p in new if new[p]['sha256']!=old[p]['sha256']}==DELTA
 assert read(APPROVAL)['literal_override_changes']=={p:h for p,h in DELTA.items() if p.startswith('clients/')}
 old_live=prior.snapshot();assert set(old_live['mismatches'])==set(DELTA)
 current={p:sha(ROOT/p) for p in new}
 return {'count':54,'sha256':current,'mismatches':[p for p in new if current[p]!=new[p]['sha256']],'approved_delta':DELTA,'unchanged':51,'checkpoint_sha256':CHECKPOINT_SHA}
'''
(H/'source_expectations_confirm.py').write_text(utility,encoding='utf-8')
(H/'supervisor.py').write_text((OLD/'supervisor.py').read_text().replace('import source_expectations_restore as o','import source_expectations_confirm as o'),encoding='utf-8')
for name in ('running_exit.mjs','console_capture.mjs'):
 (H/name).write_text((OLD/name).read_text().replace('qa_cycle_18_deleted_program_reentry_v1_resume1',NAME),encoding='utf-8')
sys.path.insert(0,str(H));sys.path.insert(0,str(ROOT));import source_expectations_confirm as o
from preflight import profile_snapshot
from tools.qa import qa_harness as q
source=o.snapshot();assert not source['mismatches'];runtime=o.facts()
assert runtime==read(OLD/'verification.json')['runtime']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
gate=E/'orchestrator/pre_qa_32_post_abort_confirm_ready.json';assert sha(gate)=='aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a'
g=read(gate);assert g['result']=='PRE_QA_READY' and not g['failed_required_ids'] and len(g['evidence'])==118 and g['checkpoint_sha256']==o.CHECKPOINT_SHA
profile=profile_snapshot(Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json'))
assert profile['raw_sha256']=='653ad00d7ac13cfda50b25f13b3f9160b18bb618970dfa6ed677eb6255733177'
assert profile==read(E/'qa_cycle_18_remaining_error_collection_v1/dependency_after.json')['profile']
guard='''"""Exact ABORT prerequisite then one current-generation confirmation; no extra phases."""
class PhaseGuard:
 def __init__(self):self.phase='running_exit'
 def check_trial(self,count):
  if type(count) is not int or count<0 or count>(2 if self.phase=='confirmation' else 1):raise AssertionError('trial_phase_limit')
 def unlock_second(self,trials,aborted,stopped,accepted_aborts):
  if self.phase!='running_exit' or type(trials) is not int or trials!=1 or aborted is not True or stopped is not True or type(accepted_aborts) is not int or accepted_aborts!=1:raise AssertionError('durable_running_exit_required')
  self.phase='confirmation'
 def confirm(self,trials,starts,aborts,trial_state):
  if self.phase!='confirmation' or type(trials) is not int or trials!=2 or type(starts) is not int or starts!=2 or type(aborts) is not int or aborts!=1 or trial_state not in ('RUNNING','COMPLETE'):raise AssertionError('exact_second_START_required')
  self.phase='confirmed'
'''
(H/'phase_guard.py').write_text(guard,encoding='utf-8')
native=(OLD/'native_observer.py').read_text()
native=native.replace("('snapshot','second_trial','seal_reentry','acceptance','media_loss')","('snapshot','second_trial','confirm_second')")
native=native.replace("('connected','ready','completed','complete_exit','reconnected','acceptance','running_exit','aborted_reconnected','media_loss','final_connected')","('connected','ready','running_exit','aborted_reconnected','ready2','confirmed_second_start','final')")
start=native.index("                check('action_phase_pair'")
end=native.index("                write(f'action_{action_index}_result.json'",start)
native=native[:start]+'''                check('action_phase_pair',(name=='second_trial' and label=='aborted_reconnected') or (name=='confirm_second' and label=='confirmed_second_start') or (name=='snapshot' and label not in ('aborted_reconnected','confirmed_second_start')))
                stopped=not playing and not service.trial_status()['logger']['active']
                journal_rows=[json.loads(line) for line in (OUT/('journal_'+label+'_before.ndjson')).read_text().splitlines()]
                accepted_aborts=sum(row.get('phase')=='outcome' and row.get('command')=='ABORT' and row.get('accepted') is True for row in journal_rows)
                accepted_starts=sum(row.get('phase')=='outcome' and row.get('command')=='START' and row.get('accepted') is True for row in journal_rows)
                if name=='second_trial':
                    phase.unlock_second(trial_count,service.status().state.value=='aborted',stopped,accepted_aborts)
                    check('running_exit_before_confirmation',accepted_starts==1,{'accepted_starts':accepted_starts,'accepted_aborts':accepted_aborts,'state':service.status().state.value})
                elif name=='confirm_second':
                    phase.confirm(trial_count,accepted_starts,accepted_aborts,service.trial_status()['state'])
                    write('second_START_accepted.json',{'utc':time.time(),'trials':trial_count,'accepted_starts':accepted_starts,'accepted_aborts':accepted_aborts,'state':service.trial_status()['state'],'simulated_input_provenance_requires_separate_UI_evidence':True})
                    check('second_START_exactly_once',True)
'''+native[end:]
start=native.index("        if phase.phase=='complete_reentry'")
end=native.index("        write('observer_stop.json'",start)
native=native[:start]+"        write('phase_final.json',{'phase':phase.phase,'trials':trial_count,'confirmation_accepted':phase.phase=='confirmed'})\n"+native[end:]
(H/'native_observer.py').write_text(native,encoding='utf-8')
tests='''import unittest
from phase_guard import PhaseGuard
class FocusedTests(unittest.TestCase):
 def test_exact_abort_prerequisite(self):
  for args in [(0,True,True,1),(1,False,True,1),(1,True,False,1),(1,True,True,0),(1,True,True,2),(True,True,True,1)]:
   with self.assertRaises(AssertionError):PhaseGuard().unlock_second(*args)
  g=PhaseGuard();g.check_trial(1)
  with self.assertRaises(AssertionError):g.check_trial(2)
  g.unlock_second(1,True,True,1);g.check_trial(2)
  with self.assertRaises(AssertionError):g.unlock_second(1,True,True,1)
 def test_second_start_exact_counts_and_state(self):
  for args in [(1,2,1,'RUNNING'),(2,1,1,'RUNNING'),(2,3,1,'RUNNING'),(2,2,0,'RUNNING'),(2,2,2,'RUNNING'),(2,2,1,'READY'),(True,2,1,'RUNNING')]:
   g=PhaseGuard();g.unlock_second(1,True,True,1)
   with self.assertRaises(AssertionError):g.confirm(*args)
  for state in ('RUNNING','COMPLETE'):
   g=PhaseGuard();g.unlock_second(1,True,True,1);g.confirm(2,2,1,state);self.assertEqual(g.phase,'confirmed')
   with self.assertRaises(AssertionError):g.check_trial(3)
   with self.assertRaises(AssertionError):g.confirm(2,2,1,state)
if __name__=='__main__':unittest.main()
'''
(H/'test_phase_guard.py').write_text(tests,encoding='utf-8')
driver='''import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {stableFocus} from './running_exit.mjs';
export function pose(state,yaw,pitch){return state.includes('"yaw":'+yaw+',')&&state.includes('"pitch":'+pitch+',');}
export async function confirmSecond(ax,tab,out,now=()=>performance.now()){
 if(typeof out!=='string'||!out.endsWith('/qa_cycle_18_post_abort_confirm_v1'))throw new Error('explicit_output_required');
 const started=now(),events=[];let error=null,submitted=false;
 const record=state=>{events.push({utc:new Date().toISOString(),elapsed_ms:now()-started,state});};
 try{
  let state=await ax.getAXState({emit:false,disableDiffing:true});record(state);
  if(!state.includes('Start this demo?')||!pose(state,0,0)||!state.includes('"selectstart":0,')||!state.includes('"selectend":0,'))throw new Error('fresh_generation_zero_pose_required');
  await tab.playwright.getByRole('button',{name:'Look left',exact:true}).press('Enter');
  await tab.playwright.getByRole('button',{name:'Look down',exact:true}).press('Enter');
  state=await ax.getAXState({emit:false,disableDiffing:true});record(state);
  state=await stableFocus(ax,state,'confirm','Start this demo?',s=>{record(s);if(!pose(s,5,-5))throw new Error('current_pose_changed');},Math.min(started+5000,now()+2000),now);
  if(!pose(state,5,-5)||now()-started>5000)throw new Error('current_pose_or_deadline');
  submitted=true;
  await tab.playwright.getByRole('button',{name:'Pinch press',exact:true}).press('Enter');
  await tab.playwright.getByRole('button',{name:'Pinch release',exact:true}).press('Enter');
  record(await ax.getAXState({emit:false,disableDiffing:true}));
 }catch(e){error=['fresh_generation_zero_pose_required','current_pose_changed','current_pose_or_deadline','focus_acquisition_deadline','focus_context_changed','focus_dwell_not_observed'].includes(e.message)?e.message:'tool_action_error';}
 const result={started_utc:events[0]?.utc,elapsed_ms:now()-started,error,submitted_once:submitted,events,accepted_START_requires_separate_native_journal:true,no_DOM_Confirm_fallback:true};
 await writeFile(join(out,'confirm_second_batch.json'),JSON.stringify(result,null,2)+'\\n',{flag:'wx'});
 return {error,submitted_once:submitted,elapsed_ms:result.elapsed_ms};
}
'''
(H/'confirm_second.mjs').write_text(driver,encoding='utf-8')
node_test='''import {test} from 'node:test';import assert from 'node:assert/strict';import {mkdtemp,mkdir,readFile,rm} from 'node:fs/promises';import {tmpdir} from 'node:os';import {join} from 'node:path';import {confirmSecond} from './confirm_second.mjs';
async function fixture(mode){let t=0,reads=0,actions=[];const root=await mkdtemp(join(tmpdir(),'qa-confirm-'));const out=join(root,'qa_cycle_18_post_abort_confirm_v1');await mkdir(out);const zero='heading Start this demo? {"yaw":0,"pitch":0,"selectstart":0,"selectend":0,"focus":null}';const target='heading Start this demo? {"yaw":5,"pitch":-5,"selectstart":0,"selectend":0,"focus":"confirm"}';const ax={getAXState:async()=>{t+=100;reads++;return reads===1?(mode==='stale'?target:zero):(mode==='lost'?target.replace('"confirm"','null'):target);}};const tab={playwright:{getByRole:(role,{name})=>({press:async(key)=>actions.push([name,key])})}};try{return {result:await confirmSecond(ax,tab,out,()=>t),actions,receipt:JSON.parse(await readFile(join(out,'confirm_second_batch.json'),'utf8'))};}finally{await rm(root,{recursive:true,force:true});}}
test('current zero pose then keyboard5/-5 and stable focus submit one pinch',async()=>{const r=await fixture('ok');assert.equal(r.result.error,null);assert.equal(r.result.submitted_once,true);assert.deepEqual(r.actions.map(x=>x[0]),['Look left','Look down','Pinch press','Pinch release']);assert.ok(r.receipt.events.length>=5);});
test('stale initial pose refuses any input',async()=>{const r=await fixture('stale');assert.equal(r.result.error,'fresh_generation_zero_pose_required');assert.equal(r.actions.length,0);assert.equal(r.result.submitted_once,false);});
test('missing focus cannot submit or retry START',async()=>{const r=await fixture('lost');assert.ok(r.result.error);assert.equal(r.result.submitted_once,false);assert.deepEqual(r.actions.map(x=>x[0]),['Look left','Look down']);});
'''
(H/'test_confirm_second.mjs').write_text(node_test,encoding='utf-8')
recipe.update(schema='task32_post_abort_confirm_v1',regular_production_count=18,source_checkpoint_sha256=o.CHECKPOINT_SHA,gate_sha256=sha(gate),gate_path='orchestrator/pre_qa_32_post_abort_confirm_ready.json',profile_facts=profile,proposed_output=str((E/NAME).relative_to(ROOT)).replace('\\','/'),approved_source_delta=o.DELTA,status='PREPARATION_NOT_RUNTIME_ADMITTED',runtime_authorized=False)
recipe.pop('resume',None);recipe['diagnostic_bounds'].update(connects=2,xr_entry_attempts=2,local_exit=1);recipe['bounds']['snapshots']=7
recipe['static_pins'].update(o.DELTA)
for p in (o.CHECKPOINT,o.APPROVAL,gate):recipe['static_pins'][str(p.relative_to(ROOT)).replace('\\','/')]=sha(p)
recipe['static_pin_count']=len(recipe['static_pins'])
recipe['exact_input']='At most2 unchanged no_warning trials: runningEXIT/oneABORT solely required failed-state setup, then secondSTART solely current-generation simulated Confirm proof. No thirdgeneration/loss/newcompletion/Meta/warning/audio test.'
recipe['phases']={'A':'Generation1 decoded/Prepare/firstSTART runningEXIT acceptedoneABORT/stopped/disposal; necessary ABORTED prerequisite only','B':'Generation2 Connected/newstream/BOTHdecoded and visible0/0/currentinput; Ready/STARTmodal, keyboard5/-5/stablefocus>=250ms/onepinch, exactsecondSTART, then owned cleanup'}
recipe['loss_seams']={};recipe['scope_rows']=['GEN2_CONFIRM_FOCUS'];recipe['helper_tests']='Only affected phaseguard and second-confirmation driver fixtures fresh; unchanged prior runningEXIT/console/cleanup exact namespace-equivalence reuse.'
recipe['failure_policy']='New independent errors record/stop/report, no investigation/test/fix. CloudXR connection-only issue may be restarted ONLY after sealed cleanup and fresh exact Root admission/manual enrollment, no automatic newlease here.'
recipe['overall_pass']=False
save('recipe.json',recipe);save('current_profile.json',profile)
(H/'browser_steps.md').write_text('''# Focused known post-ABORT confirmation only

Current Root admission required. Verify current source54/Gate32/external105+13/static/package/history and installed inventory before finite credentials. Native79/settings17/soleStudyService/PIDlistener/defaultTLS then fresh Root manual enrollment. No secret entry automation. Prepare managed browser, explicit current output and bounded console before lease.

One session: max2 unchanged no_warning trials,2Connect/2Enter,1runningEXIT. Existing900grant/780native/840parent,120wall/20sim/3000updates unchanged. No thirdgeneration, new loss/completion/warning/audio/Meta/quality/desktop/science test, pose search, DOMConfirm fallback or renderer diagnostics.

1. First Connect/Enter actual BOTH decoded. Ordinary visible selection/Prepare provides actual PREPARED/Ready. Open STARTmodal, acquire current simulatedConfirmfocus, then unchanged running_exit batch: >=250msfocus, pinchSTART, Running, acquired EXIT and Confirm pinches within9s/11sim trial. Require exactlyacceptedSTART1/ABORT1 and freshactualnonrunning/disposal. No retry if acquisition missed.
2. Second ordinaryConnect/Enter; require ABORTED/noautoSTART, newConnected/stream_started/BOTHdecoded separately. Record visible developer counters/currentyaw0/pitch0, no reset/recenter or private state. Publish second_trial/aborted_reconnected; nativeguard requires trial1/actualaborted/stopped/oneABORT/oneSTART. No failureclassification from counters alone.
3. Ordinary select/Prepare whenrequired, actual Ready/PREPARED; snapshotready2. STARTmodal through visibleordinaryUI only. confirmSecond(ax,tab,out) freshlyrequires0/0/currentselect0/0, uses actual visible keyboardLookleft/Lookdown once to5/-5, requires continuoussameConfirmfocus>=250ms, then onePinchpress/release. No DOMConfirm, pose-search or duplicateSTART. Preserve initial/target/focus/frame/input provenance in receipt.
4. Require real currentRunning and durableacceptedSTART2total/ABORT1/trialcount2; publish confirm_second/confirmed_second_start. No autoSTART, stale-handler or duplicate-command acceptance. Source-backed testfixtures prove retiredhandler specifics offline; runtime claim only actual current counters/events and journal. If secondSTART accepted, let existing short trial stop naturally for safe cleanup without claiming a new completion acceptance test. No thirdtrial or reset/loss/reconnect.
5. Capture bounded existing finiteconsole outcome immediately; no rawSDK/network/auth/getters. Pagehide/stop under owned guards; verify inputview/resource removal, naturalexit/source/profile/history. Anynewindependenterror recordandstop without investigation or extra tests. ACloudXRconnection-only restart needs Rootnewadmission/freshmanualDone after sealedcleanup; this recipe itself authorizes no retry.

Seven unique IPC labels: snapshot/connected, snapshot/ready, snapshot/running_exit, second_trial/aborted_reconnected, snapshot/ready2, confirm_second/confirmed_second_start, snapshot/final. Publicobserver only, no directservicecommands. Console12calls/512byte limit unchanged. Current output qa_cycle_18_post_abort_confirm_v1; browserproof not inferred from nativephase. Historical unrecorded anchor remains UNKNOWN; actualfailedinput fix requires this liveproof. Same ownerauthorized18, noautocycle19 orGit.
''',encoding='utf-8')
for name in ('native_observer.py','phase_guard.py','supervisor.py','source_expectations_confirm.py'):compile((H/name).read_text(),name,'exec')
save('independent_admission.json',{'source':source,'gate_sha256':sha(gate),'anchors':{'original':o.EXPECTED,'warning':o.WARNING_EXPECTED},'profile':profile,'runtime':runtime,'runtime_authorized':False})
def run(name,argv,bound):
 started=time.time();result={'argv':argv,'timeout_seconds':bound,'runtime_before':o.facts()}
 with (H/(name+'.log')).open('xb') as log:
  try:result['exit']=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=bound,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','XR_GATEWAY_WEBSOCKETS_PATH':o.WS}).returncode
  except subprocess.TimeoutExpired:result.update(exit=None,timed_out=True)
 result.update(elapsed_s=time.time()-started,runtime_after=o.facts());save(name+'.json',result);print(json.dumps({'phase':name,'exit':result['exit']}),flush=True)
 assert result['exit']==0 and result['runtime_before']==result['runtime_after']==runtime
run('input',[str(o.NODE),'--test','--test-reporter=tap',str(ROOT/'clients/xr_participant/tests/input.test.mjs')],60)
run('composition',[str(o.PYTHON),'-B','-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v'],90)
run('helper_guard',[str(o.PYTHON),'-B','-m','unittest','discover','-s',str(H),'-p','test_phase_guard.py','-v'],30)
run('helper_confirm',[str(o.NODE),'--test','--test-reporter=tap',str(H/'test_confirm_second.mjs')],30)
print(json.dumps({'status':'AFFECTED_CHECKS_READY_FOR_REUSE_FINALIZATION','path':str(H)}))
