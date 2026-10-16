import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';

export function button(state,label){
  const matches=[...state.matchAll(/^\s*(\d+) button ([^\r\n]+)$/gm)].filter(m=>m[2]===label||m[2].startsWith(label+', ID:'));
  if(matches.length!==1||matches[0][2].includes('disabled'))throw new Error('visible_button_not_unique');
  return Number(matches[0][1]);
}
export function focus(state,id){return state.includes('"focus":"'+id+'"');}

// One managed CUA call, no hidden page JS, app calls, waits, native commands or model-turn pauses.
export async function runningExit(tab,out){
  if(typeof out!=='string'||!out.endsWith('/qa_cycle_18_combined_reentry_v2'))throw new Error('explicit_output_required');
  let state=await tab.getAXState({emit:false,disableDiffing:true});
  if(!state.includes('Start this demo?')||!focus(state,'confirm'))throw new Error('fresh_start_confirm_focus_required');
  const started=performance.now(),events=[];let error=null;
  const bounded=()=>{if(performance.now()-started>9000)throw new Error('acquisition_deadline');};
  async function click(index,label){bounded();const begin=performance.now();await tab.click(index);events.push({action:label,utc:new Date().toISOString(),start_ms:begin-started,end_ms:performance.now()-started});}
  async function observe(label){state=await tab.getAXState({emit:false,disableDiffing:true});events.push({observation:label,utc:new Date().toISOString(),elapsed_ms:performance.now()-started,state});bounded();}
  async function pinch(label){const press=button(state,'Pinch press'),release=button(state,'Pinch release');await click(press,label+'_press');await click(release,label+'_release');await observe(label);}
  async function aim(yaw,pitch,id){
    const reset=button(state,'Reset simulated pose'),horizontal=button(state,yaw>0?'Look left':'Look right'),vertical=button(state,pitch>0?'Look up':'Look down');
    await click(reset,'reset_simulated_pose');
    for(let n=0;n<Math.abs(yaw)/5;n++)await click(horizontal,'look_horizontal');
    for(let n=0;n<Math.abs(pitch)/5;n++)await click(vertical,'look_vertical');
    await observe('focus_'+id);if(!focus(state,id))throw new Error('focus_not_acquired');
  }
  try{
    await pinch('confirm_START');
    if(!state.includes('heading Running'))throw new Error('running_not_observed');
    await aim(-5,-25,'exit');await pinch('EXIT');
    if(!state.includes('Exit this demo?'))throw new Error('exit_confirmation_not_observed');
    await aim(5,-5,'confirm');await pinch('confirm_EXIT');
  }catch(e){error=e.name==='Error'?e.message:'tool_action_error';}
  const result={started_utc:events[0]?.utc??null,elapsed_ms:performance.now()-started,deadline_ms:9000,error,events,trial_count_limit:2,ABORT_acceptance_requires_separate_journal_and_fresh_native_truth:true};
  await writeFile(join(out,'running_exit_batch.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
  return {error,elapsed_ms:result.elapsed_ms,actions:events.filter(e=>e.action).length};
}
