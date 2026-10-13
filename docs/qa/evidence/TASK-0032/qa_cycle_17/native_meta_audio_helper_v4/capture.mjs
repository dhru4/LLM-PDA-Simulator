// Approved native Sky API only. Import in node_repl after runtime admission.
// Caller must select one fresh returned Meta Window and visually qualify its pixels.
import fs from 'node:fs/promises';
import path from 'node:path';
import {performance} from 'node:perf_hooks';
import {createHash} from 'node:crypto';
const MiB=1024*1024;
const stamp=()=>({utc_ms:Date.now(),monotonic_ms:performance.now()});
async function writeJson(file,value){await fs.writeFile(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});}
function location(out){
 const p=path.resolve(out);
 if(!p.startsWith(path.resolve('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032')+path.sep))throw Error('current task output required');
 return p;
}
export async function captureOne({sky,window,out,name,remainingBytes=4*MiB,retainWindow=()=>{}}){
 out=location(out);
 if(!/^(qualification_[12]|frame_\d\d|clear)$/.test(name))throw Error('bounded capture name');
 if(!Number.isSafeInteger(remainingBytes)||remainingBytes<0||remainingBytes>64*MiB)throw Error('invalid remaining byte budget');
 const begin=stamp();
 const state=await sky.get_window_state({window,include_screenshot:true,include_text:false});
 const end=stamp();
 if(state.window.id!==window.id||state.window.app!==window.app)throw Error('returned window mismatch');
 retainWindow(state.window);
 const shots=state.screenshots??[];
 if(shots.length!==1)throw Error('single native preview screenshot required');
 const match=/^data:image\/(png|jpeg);base64,([A-Za-z0-9+/=]+)$/.exec(shots[0].url);
 if(!match)throw Error('documented data URL required');
 const bytes=Buffer.from(match[2],'base64');
 if(bytes.length>4*MiB)throw Error('per image cap');
 if(bytes.length>remainingBytes)throw Error('remaining byte cap before persistence');
 const row={name,begin,end,window:{id:state.window.id,app:state.window.app,title:state.window.title},
  screenshot_id:shots[0].id,width:shots[0].width,height:shots[0].height,bytes:bytes.length,
  sha256:createHash('sha256').update(bytes).digest('hex'),file:name+(match[1]==='png'?'.png':'.jpg')};
 await fs.writeFile(path.join(out,row.file),bytes,{flag:'wx'});
 await writeJson(path.join(out,name+'.json'),row);
 return row;
}
export async function readyAndCapture({sky,window,out,operatorReady,qualification}){
 out=location(out);
 const input=JSON.parse(await fs.readFile(path.join(out,'run_input.json'),'utf8'));
 if(operatorReady.run_id!==input.run_id||operatorReady.ready_to_listen!==true
  ||operatorReady.actual_native_cockpit_highway_seen!==true||operatorReady.interference_or_mute!==false
  ||typeof operatorReady.output_endpoint!=='string'||!operatorReady.output_endpoint
  ||operatorReady.output_endpoint.length>128||!Number.isFinite(operatorReady.observed_utc)
  ||Date.now()/1000-operatorReady.observed_utc<0||Date.now()/1000-operatorReady.observed_utc>120)throw Error('genuine fresh operator readiness required');
 if(qualification.actual_native_preview!==true||qualification.window_id!==window.id
  ||qualification.window_app!==window.app||!['left','right','both'].includes(qualification.native_view_identified)
  ||!Number.isFinite(qualification.observed_utc)||Date.now()/1000-qualification.observed_utc<0
  ||Date.now()/1000-qualification.observed_utc>120||qualification.capture_gap_practical!==true)throw Error('fresh actual native pixel qualification required');
 if(!/^qualification_attempt_[12]\.json$/.test(qualification.timing_receipt??''))throw Error('bounded qualification timing receipt required');
 const qualifiedTiming=JSON.parse(await fs.readFile(path.join(out,qualification.timing_receipt),'utf8'));
 if(qualifiedTiming.usable_timing!==true||qualifiedTiming.window?.id!==window.id||qualifiedTiming.window?.app!==window.app)throw Error('current target timing not qualified');
 const readiness={...operatorReady,native_capture_qualified:true,capture_target:'Meta XR Simulator native preview',native_view_identified:qualification.native_view_identified};
 await writeJson(path.join(out,'qualification_accepted.json'),qualification);
 const receiptBegin=stamp();
 await fs.writeFile(path.join(out,'operator_ready.tmp'),JSON.stringify(readiness)+'\n',{flag:'wx'});
 await fs.rename(path.join(out,'operator_ready.tmp'),path.join(out,'operator_ready.json'));
 const start=stamp(),rows=[];let burstBytes=0,stop=null;
 try{
  for(let i=0;i<21;i++){
   const remaining=start.monotonic_ms+i*500-performance.now();
   if(remaining>0)await new Promise(r=>setTimeout(r,remaining));
   if(performance.now()-start.monotonic_ms>=12000){stop='12s_bound';break;}
   const row=await captureOne({sky,window,out,name:'frame_'+String(i).padStart(2,'0'),remainingBytes:52*MiB-burstBytes,retainWindow:w=>{window=w;}});
   burstBytes+=row.bytes;rows.push(row);
   if(burstBytes>52*MiB)throw Error('52MiB burst cap;12MiB reserved for two qualification and clear images');
   if(performance.now()-start.monotonic_ms>12000){stop='capture_crossed_12s_bound';break;}
  }
 }catch(error){stop=String(error?.message??'capture_error').slice(0,160);}
 const ledger={receiptBegin,start,end:stamp(),rows,burstBytes,reserved_external_bytes:12*MiB,
  image_max:24,per_image_max:4*MiB,total_max:64*MiB,stop,
  optical_source_timing:'UNMEASURED; host capture brackets only; inspect positive pixels and correlate native samples'};
 await writeJson(path.join(out,'capture_ledger.json'),ledger);
 return ledger;
}
