// External evidence bookkeeping only. One sequential claim; no UI/runtime calls.
import * as fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
const MAX=4*1024*1024,TOTAL=64*1024*1024;
const write=(root,name,value)=>fs.writeFile(root+'/'+name,JSON.stringify(value),{flag:'wx'});
export const stamp=()=>({utc_ms:Date.now(),monotonic_ms:performance.now()});
export async function initialize(root){
 await fs.mkdir(root); // Exact new QA evidence subdirectory, never overwrite.
 await write(root,'counter-00.json',{ordinal:0,images:0,bytes:0,qualification:0,trial:0,next:'native_window',unknown:false,last_end_utc_ms:null,estimate_ms:0});
}
export async function markStart(root,actionCompletionUtcMs){
 if(!Number.isSafeInteger(actionCompletionUtcMs)||actionCompletionUtcMs>Date.now()||Date.now()-actionCompletionUtcMs>12000)throw Error('UNKNOWN');
 await write(root,'start.json',{action_completion_utc_ms:actionCompletionUtcMs,deadline_utc_ms:actionCompletionUtcMs+12000});
}
export async function begin(root,phase,surface){
 if(!['qualification','trial'].includes(phase)||!['native_window','browser_stereo'].includes(surface))throw Error('UNKNOWN');
 const names=(await fs.readdir(root)).filter(name=>/^counter-\d{2}\.json$/.test(name)).sort();
 if(!names.length||names.length>25)throw Error('UNKNOWN');
 const previous=JSON.parse(await fs.readFile(root+'/'+names.at(-1),'utf8'));
 if(previous.unknown||previous.images>=24||previous.bytes+MAX>TOTAL||previous.next!==surface||previous[phase]>=(phase==='qualification'?4:20))throw Error('UNKNOWN');
 let deadline=null;
 if(phase==='trial'){
  const start=JSON.parse(await fs.readFile(root+'/start.json','utf8'));deadline=start.deadline_utc_ms;
  if(previous.qualification<2||Date.now()+previous.estimate_ms>=deadline)throw Error('UNKNOWN');
  if(previous.trial===0)previous.last_end_utc_ms=start.action_completion_utc_ms;
 }else{try{await fs.stat(root+'/start.json');throw Error('UNKNOWN');}catch(error){if(error.code!=='ENOENT')throw error;}}
 const ordinal=previous.ordinal+1,key=String(ordinal).padStart(2,'0');
 const claim={ordinal,pair:Math.floor(previous[phase]/2)+1,phase,surface,deadline_utc_ms:deadline};
 await write(root,'claim-'+key+'.json',claim); // Crash/overlap blocks reuse, never retry.
 return {root,key,previous,claim};
}
function dimensions(bytes){
 // Read encoded dimensions only; preserve bytes without decoding/recompression.
 if(bytes[0]!==255||bytes[1]!==216)return null;
 for(let i=2;i+9<bytes.length;){
  if(bytes[i++]!==255)return null;while(bytes[i]===255)i++;
  const marker=bytes[i++];if(marker===217||marker===218)return null;
  const size=bytes[i]*256+bytes[i+1];if(size<2||i+size>bytes.length)return null;
  if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker))return {width:bytes[i+5]*256+bytes[i+6],height:bytes[i+3]*256+bytes[i+4]};i+=size;
 }return null;
}
export async function finish(ticket,start,end,{bytes=null,dataUrl=null,width=null,height=null,returned=1,error=false}={}){
 const {root,key,previous,claim}=ticket;
 let mime='image/jpeg',encodedBytes=bytes?.byteLength??0,oversize=false,ambiguous=returned!==1,filename=null,digest=null;
 if(dataUrl!==null){
  const prefix=/^data:image\/(png|jpeg);base64,/.exec(dataUrl);
  if(!prefix)error=true;
  else{mime='image/'+prefix[1];encodedBytes=dataUrl.length-prefix[0].length;
   oversize=encodedBytes>4*Math.ceil(MAX/3);
   if(!oversize){const body=dataUrl.slice(prefix[0].length);if(!/^[A-Za-z0-9+/]*={0,2}$/.test(body))error=true;else bytes=Buffer.from(body,'base64');}
  }
 }
 const size=bytes?.byteLength??0;
 oversize=oversize||size>MAX||previous.bytes+size>TOTAL;
 const late=claim.deadline_utc_ms!==null&&end.utc_ms>claim.deadline_utc_ms;
 const invalidTime=end.utc_ms<start.utc_ms||end.monotonic_ms<start.monotonic_ms;
 if(bytes&&mime==='image/jpeg'){const image=dimensions(bytes);if(!image)error=true;else{width??=image.width;height??=image.height;}}
 if(bytes&&mime==='image/png'){
  if(bytes.length<24||Buffer.from(bytes.subarray(0,8)).toString('hex')!=='89504e470d0a1a0a')error=true;
  else{const header=Buffer.from(bytes);width??=header.readUInt32BE(16);height??=header.readUInt32BE(20);}
 }
 if(!bytes||!Number.isInteger(width)||!Number.isInteger(height)||width<1||height<1)error=true;
 if(!error&&!ambiguous&&!oversize&&previous.images+returned<=24){
  filename='capture-'+key+(mime==='image/png'?'.png':'.jpg');await fs.writeFile(root+'/'+filename,bytes,{flag:'wx'});digest=createHash('sha256').update(bytes).digest('hex');
 }
 const persisted=stamp(),unknown=error||ambiguous||oversize||late||invalidTime||previous.images+returned>24;
 const row={...claim,start_utc_ms:start.utc_ms,end_utc_ms:end.utc_ms,start_monotonic_ms:start.monotonic_ms,end_monotonic_ms:end.monotonic_ms,
  elapsed_ms:end.monotonic_ms-start.monotonic_ms,tool_turn_gap_utc_ms:previous.last_end_utc_ms===null?null:start.utc_ms-previous.last_end_utc_ms,
  persisted_utc_ms:persisted.utc_ms,encoded_bytes:encodedBytes,image_bytes:size,width,height,mime,filename,sha256:digest,returned_images:returned,success:!unknown,late,oversize,ambiguous};
 await write(root,'capture-'+key+'.json',row);
 await write(root,'counter-'+key+'.json',{ordinal:claim.ordinal,images:previous.images+returned,bytes:previous.bytes+(filename?size:0),
  qualification:previous.qualification+(claim.phase==='qualification'?returned:0),trial:previous.trial+(claim.phase==='trial'?returned:0),
  next:claim.surface==='native_window'?'browser_stereo':'native_window',unknown,last_end_utc_ms:end.utc_ms,
  estimate_ms:Math.max(previous.estimate_ms,persisted.utc_ms-start.utc_ms,previous.last_end_utc_ms===null?0:start.utc_ms-previous.last_end_utc_ms)});
 return row; // Fixed metadata only; never image payload or target identifiers.
}
