import {open} from 'node:fs/promises';
import {join} from 'node:path';
const finite=n=>typeof n==='number'&&Number.isFinite(n);
export function identityMatches(expected,owned,ready){
 return expected&&Number.isSafeInteger(expected.ProcessId)&&expected.ProcessId>0&&Number.isSafeInteger(expected.ParentProcessId)&&expected.ParentProcessId>0&&typeof expected.CreationUtc==='string'&&typeof expected.ExecutablePath==='string'&&['ProcessId','ParentProcessId','CreationUtc','ExecutablePath'].every(k=>expected[k]===owned?.[k])&&ready?.pid===expected.ProcessId&&ready.ready===true&&ready.public_service_health===true&&finite(ready.utc);
}
export function qualify(sample,wallSeconds,readyUtc){
 if(!sample||!finite(wallSeconds)||!finite(readyUtc)||!finite(sample.utc)||!finite(sample.time_s)||sample.time_s<0)return {qualified:false,reason:'invalid_sample_clock'};
 const age=wallSeconds-sample.utc,margin=11-sample.time_s-age;
 if(age<0||sample.utc<readyUtc)return {qualified:false,reason:'invalid_sample_clock'};
 if(age>1)return {qualified:false,reason:'stale_sample',age_s:age};
 if(sample.runtime_state!=='running'||sample.trial_state!=='MANUAL_DRIVING'||sample.logger_active!==true||!Array.isArray(sample.events_fired)||!sample.events_fired.includes('diagnostic_early_tor'))return {qualified:false,reason:'post_tor_state_not_observed',age_s:age};
 if(margin<5.75)return {qualified:false,reason:'insufficient_margin',age_s:age,remaining_margin_s:margin};
 return {qualified:true,reason:null,age_s:age,remaining_margin_s:margin,sample_utc:sample.utc,time_s:sample.time_s};
}
export async function boundedJson(path){
 const file=await open(path,'r');try{const bytes=Buffer.alloc(65537);const {bytesRead}=await file.read(bytes,0,bytes.length,0);if(bytesRead>65536)throw new Error('sample_size_bound');return JSON.parse(bytes.subarray(0,bytesRead).toString('utf8'));}finally{await file.close();}
}
export async function waitPostTor({out,expected,read=boundedJson,now=()=>performance.now(),wall=()=>Date.now()/1000,pace=ms=>new Promise(resolve=>setTimeout(resolve,ms))}){
 if(typeof out!=='string'||!out.endsWith('/qa_cycle_18_post_abort_stable_exit_v1_resume1'))throw new Error('explicit_output_required');
 const owned=await read(join(out,'ownership.json')),ready=await read(join(out,'native_ready.json'));
 if(!identityMatches(expected,owned,ready))throw new Error('owned_run_identity_mismatch');
 const began=now(),samples=[];
 for(let i=0;i<24;i++){
  if(now()-began>=6000)break;
  const sample=await read(join(out,'native_current.json'));const result=qualify(sample,wall(),ready.utc);samples.push({read:i+1,elapsed_ms:now()-began,...result,sample});
  if(now()-began>6000)return {qualified:false,reads:i+1,elapsed_ms:now()-began,samples,reason:'post_tor_wait_deadline'};
  if(result.qualified)return {qualified:true,reads:i+1,elapsed_ms:now()-began,samples};
  if(['invalid_sample_clock','insufficient_margin'].includes(result.reason))return {qualified:false,reads:i+1,elapsed_ms:now()-began,samples,reason:result.reason};
  if(i<23)await pace(250);
 }
 return {qualified:false,reads:samples.length,elapsed_ms:now()-began,samples,reason:'post_tor_wait_deadline'};
}
// Pure fixture contract only; runtime unlocking stays in unchanged native PhaseGuard.
export function durableStopped(receipt,state){return receipt?.accepted===true&&receipt.audit==='durable'&&state?.runtime_state==='aborted'&&state.timeline===false&&state.logger_active===false;}
