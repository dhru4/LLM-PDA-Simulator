import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {stableFocus} from './running_exit.mjs';
export function pose(state,yaw,pitch){return state.includes('"yaw":'+yaw+',')&&state.includes('"pitch":'+pitch+',');}
export async function confirmSecond(ax,tab,out,now=()=>performance.now()){
 if(typeof out!=='string'||!out.endsWith('/qa_cycle_18_post_abort_stable_exit_v1_resume1'))throw new Error('explicit_output_required');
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
 await writeFile(join(out,'confirm_second_batch.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
 return {error,submitted_once:submitted,elapsed_ms:result.elapsed_ms};
}
