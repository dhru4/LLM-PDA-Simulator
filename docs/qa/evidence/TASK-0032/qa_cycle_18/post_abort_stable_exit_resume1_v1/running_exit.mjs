import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {waitPostTor} from './stable_exit_gate.mjs';

export function button(state,label){
  const matches=[...state.matchAll(/^\s*(\d+) button ([^\r\n]+)$/gm)].filter(m=>m[2]===label||m[2].startsWith(label+', ID:'));
  if(matches.length!==1||matches[0][2].includes('disabled'))throw new Error('visible_button_not_unique');
  return Number(matches[0][1]);
}
export function focus(state,id){return state.includes('"focus":"'+id+'"');}

export async function stableFocus(tab,state,id,required,record,deadline,now=()=>performance.now()){
  const end=Math.min(deadline,now()+2000);let since=null;
  for(let n=0;n<16;n++){
    const t=now();if(t>end)throw new Error('focus_acquisition_deadline');
    if(!state.includes(required))throw new Error('focus_context_changed');
    if(focus(state,id)){if(since===null)since=t;if(t-since>=250)return state;}else since=null;
    state=await tab.getAXState({emit:false,disableDiffing:true});record(state);
  }
  throw new Error('focus_dwell_not_observed');
}

const attempted=new Set();
// One managed CUA call. Native file reads are bounded QA observation, not simulator control.
export async function runningExit(tab,out,expectedIdentity){
 if(typeof out!=='string'||!out.endsWith('/qa_cycle_18_post_abort_stable_exit_v1_resume1'))throw new Error('explicit_output_required');
 if(attempted.has(out))throw new Error('one_attempt_only');attempted.add(out);
 let state=await tab.getAXState({emit:false,disableDiffing:true});
 if(!state.includes('Start this demo?')||!focus(state,'confirm'))throw new Error('fresh_start_confirm_focus_required');
 const eligibility=[];
 state=await stableFocus(tab,state,'confirm','Start this demo?',s=>eligibility.push({utc:new Date().toISOString(),state:s}),performance.now()+2000);
 const started=performance.now(),events=[];let error=null,gate=null,exitBegan=null;
 const bounded=()=>{if(exitBegan!==null&&performance.now()-exitBegan>3250)throw new Error('acquisition_deadline');};
 async function click(index,label){bounded();const begin=performance.now();await tab.click(index);events.push({action:label,utc:new Date().toISOString(),start_ms:begin-started,end_ms:performance.now()-started});bounded();}
 async function observe(label){state=await tab.getAXState({emit:false,disableDiffing:true});events.push({observation:label,utc:new Date().toISOString(),elapsed_ms:performance.now()-started,state});bounded();}
 async function pinch(label){const press=button(state,'Pinch press'),release=button(state,'Pinch release');await click(press,label+'_press');await click(release,label+'_release');await observe(label);}
 async function aim(yaw,pitch,id){
  const reset=button(state,'Reset simulated pose'),horizontal=button(state,yaw>0?'Look left':'Look right'),vertical=button(state,pitch>0?'Look up':'Look down');
  await click(reset,'reset_simulated_pose');
  for(let n=0;n<Math.abs(yaw)/5;n++)await click(horizontal,'look_horizontal');
  for(let n=0;n<Math.abs(pitch)/5;n++)await click(vertical,'look_vertical');
  await observe('focus_'+id);
  state=await stableFocus(tab,state,id,id==='exit'?'heading Running':'Exit this demo?',s=>{events.push({observation:'dwell_'+id,utc:new Date().toISOString(),elapsed_ms:performance.now()-started,state:s});bounded();},exitBegan+3250);
  if(!state.includes('"yaw":'+yaw+',')||!state.includes('"pitch":'+pitch+','))throw new Error('visible_pose_mismatch');bounded();
 }
 try{
  await pinch('confirm_START');
  const runningDeadline=performance.now()+2000;
  for(let n=0;!state.includes('heading Running')&&n<12&&performance.now()<runningDeadline;n++)await observe('await_running');
  if(!state.includes('heading Running'))throw new Error('running_not_observed');
  gate=await waitPostTor({out,expected:expectedIdentity});
  if(!gate.qualified)throw new Error(gate.reason);
  exitBegan=performance.now();await observe('post_tor_running');
  if(!state.includes('heading Running'))throw new Error('running_not_observed');
  await aim(-5,-25,'exit');await pinch('EXIT');
  if(!state.includes('Exit this demo?'))throw new Error('exit_confirmation_not_observed');
  await aim(5,-5,'confirm');await pinch('confirm_EXIT');
 }catch(e){error=['acquisition_deadline','running_not_observed','exit_confirmation_not_observed','focus_acquisition_deadline','focus_context_changed','focus_dwell_not_observed','visible_button_not_unique','visible_pose_mismatch','owned_run_identity_mismatch','sample_size_bound','invalid_sample_clock','insufficient_margin','post_tor_wait_deadline'].includes(e.message)?e.message:'tool_action_error';}
 const result={started_utc:events[0]?.utc??null,elapsed_ms:performance.now()-started,exit_elapsed_ms:exitBegan===null?null:performance.now()-exitBegan,exit_deadline_ms:3250,error,eligibility,gate,events,trial_count_limit:2,ABORT_acceptance_requires_separate_journal_and_fresh_native_truth:true};
 await writeFile(join(out,'running_exit_batch.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
 return {error,elapsed_ms:result.elapsed_ms,exit_elapsed_ms:result.exit_elapsed_ms,gate_qualified:gate?.qualified??false,actions:events.filter(e=>e.action).length};
}

