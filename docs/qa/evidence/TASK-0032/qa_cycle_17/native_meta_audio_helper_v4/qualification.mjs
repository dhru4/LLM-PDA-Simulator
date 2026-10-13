// Native QA only; instantiate AFTER current native readiness. No START or input.
import fs from 'node:fs/promises';
import path from 'node:path';
import {performance} from 'node:perf_hooks';
import {captureOne} from './capture.mjs';
const META_APP='process:D:\\MetaXR\\MetaXRSimulator.exe';
const META_TITLE='Meta XR Simulator';
export async function createQualification({sky,out,capture=captureOne,clock=()=>performance.now()}){
 out=path.resolve(out);
 if(!out.startsWith(path.resolve('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032')+path.sep))throw Error('current task output required');
 const start=clock();let attempts=0;
 await fs.writeFile(path.join(out,'qualification_session.json'),JSON.stringify({started_monotonic_ms:start,started_utc_ms:Date.now(),limit_ms:60000,max_attempts:2,source:'fresh native readiness then documented focus sequence'})+'\n',{flag:'wx'});
 return {
  async attempt(){
   if(attempts>=2||clock()-start>=60000)throw Error('qualification recovery/deadline exhausted');
   attempts++;const row={attempt:attempts,begin_utc_ms:Date.now(),begin_monotonic_ms:clock(),usable_timing:false,pixels_qualified:false};
   let retained=null;
   try{
    const candidates=(await sky.list_windows()).filter(w=>w.app===META_APP&&w.title===META_TITLE);
    row.candidates=candidates.map(w=>({app:w.app,id:w.id,title:w.title}));
    if(candidates.length!==1)throw Error('unique returned Meta window required');
    const selected=await sky.get_window({id:candidates[0].id,app:candidates[0].app});
    if(selected.id!==candidates[0].id||selected.app!==candidates[0].app)throw Error('rehydrated identity mismatch');
    if(clock()-start>=60000)throw Error('qualification deadline before activation');
    await sky.activate_window({window:selected});
    if(clock()-start>=60000)throw Error('qualification deadline before capture');
    const captureStart=clock();
    const image=await capture({sky,window:selected,out,name:'qualification_'+attempts,retainWindow:w=>{retained=w;}});
    row.capture_elapsed_ms=clock()-captureStart;
    row.image=image;
    if(!retained||retained.id!==selected.id||retained.app!==selected.app)throw Error('captured identity mismatch');
    row.window={id:retained.id,app:retained.app,title:retained.title};
    row.usable_timing=row.capture_elapsed_ms<=12000&&clock()-start<=60000;
    if(!row.usable_timing)row.error='capture_timing_unqualified';
   }catch(error){row.error=String(error?.message??'capture_failure').slice(0,160);}
   row.end_utc_ms=Date.now();row.end_monotonic_ms=clock();row.elapsed_session_ms=clock()-start;
   const receipt='qualification_attempt_'+attempts+'.json';
   await fs.writeFile(path.join(out,receipt),JSON.stringify(row,null,2)+'\n',{flag:'wx'});
   return {window:retained,receipt,row}; // Actual returned state.window, never synthesized handle.
  }
 };
}
