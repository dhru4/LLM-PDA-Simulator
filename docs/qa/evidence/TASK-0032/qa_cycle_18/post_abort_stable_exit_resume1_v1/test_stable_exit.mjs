import {test} from 'node:test';import assert from 'node:assert/strict';
import {mkdtemp,mkdir,writeFile,readFile,rm} from 'node:fs/promises';import {join} from 'node:path';import {tmpdir} from 'node:os';
import {identityMatches,qualify,waitPostTor,boundedJson,durableStopped} from './stable_exit_gate.mjs';import {runningExit} from './running_exit.mjs';
const identity={ProcessId:1,ParentProcessId:2,CreationUtc:'2026-10-11T00:00:00Z',ExecutablePath:'owned/kit.exe'};
const ready={pid:1,utc:98,ready:true,public_service_health:true};
const sample={utc:100,time_s:3.2,runtime_state:'running',trial_state:'MANUAL_DRIVING',logger_active:true,events_fired:['diagnostic_early_tor']};
test('post_tor_gate_accepts_fresh_manual_running_once',async()=>{
 let t=0,reads=0;const receipt=await waitPostTor({out:'/test/qa_cycle_18_post_abort_stable_exit_v1_resume1',expected:identity,read:async p=>p.endsWith('ownership.json')?identity:p.endsWith('native_ready.json')?ready:(reads++,reads===1?{...sample,trial_state:'AUTOMATED_DRIVING'}:sample),now:()=>t,wall:()=>100.5,pace:async ms=>{assert.equal(ms,250);t+=ms;}});
 assert.equal(receipt.qualified,true);assert.equal(receipt.reads,2);assert.equal(receipt.samples[1].remaining_margin_s,7.3);
});
test('post_tor_gate_rejects_missing_event_stale_terminal_or_insufficient_margin',async()=>{
 for(const patch of [{events_fired:[]},{trial_state:'AUTOMATED_DRIVING'},{trial_state:'COMPLETE'},{logger_active:false},{runtime_state:'aborted'},{time_s:NaN},{time_s:-1},{time_s:6},{utc:102},{utc:98}])assert.equal(qualify({...sample,...patch},100.5,98).qualified,false);
 for(const wall of [NaN,Infinity,-1])assert.equal(qualify(sample,wall,98).qualified,false);
 assert.equal(identityMatches(identity,{...identity,ProcessId:3},ready),false);assert.equal(identityMatches(identity,identity,{...ready,pid:3}),false);
 let t=0,reads=0;const r=await waitPostTor({out:'/test/qa_cycle_18_post_abort_stable_exit_v1_resume1',expected:identity,read:async p=>p.endsWith('ownership.json')?identity:p.endsWith('native_ready.json')?ready:(reads++,{...sample,trial_state:'AUTOMATED_DRIVING'}),now:()=>t,wall:()=>100.5,pace:async ms=>{t+=ms;}});assert.equal(r.qualified,false);assert.equal(reads,24);assert.ok(t<=6000);
});
test('post_tor_gate_never_retries_abort_or_unlocks_second_on_rejection',()=>{
 const stopped={runtime_state:'aborted',timeline:false,logger_active:false};
 for(const receipt of [{accepted:false,audit:'durable'},{accepted:true,audit:'unknown'},null])assert.equal(durableStopped(receipt,stopped),false);
 assert.equal(durableStopped({accepted:true,audit:'durable'},{...stopped,timeline:true}),false);assert.equal(durableStopped({accepted:true,audit:'durable'},stopped),true);
});
test('bounded_read_rejects_over64KiB_without_arbitrary_fallback',async()=>{
 const d=await mkdtemp(join(tmpdir(),'qa-stable-size-'));try{const p=join(d,'sample.json');await writeFile(p,' '.repeat(65537));await assert.rejects(boundedJson(p),/sample_size_bound/);}finally{await rm(d,{recursive:true,force:true});}
});
async function driverFixture(late){
 const d=await mkdtemp(join(tmpdir(),'qa-stable-driver-'));const out=join(d,'qa_cycle_18_post_abort_stable_exit_v1_resume1').replaceAll('\\','/');await mkdir(out);
 let phase='start',yaw=5,pitch=-5;const actions=[];const state=()=>`heading ${phase==='start'?'Start this demo?':phase==='running'?'Running':phase==='exit'?'Exit this demo?':'Demo stopped'}\n1 button Pinch press\n2 button Pinch release\n3 button Reset simulated pose\n4 button Look left\n5 button Look right\n6 button Look up\n7 button Look down\n{"yaw":${yaw},"pitch":${pitch},"focus":"${yaw===-5&&pitch===-25?'exit':'confirm'}"}`;
 await writeFile(join(out,'ownership.json'),JSON.stringify(identity));await writeFile(join(out,'native_ready.json'),JSON.stringify({...ready,utc:Date.now()/1000-10}));
 const tab={getAXState:async()=>{await new Promise(r=>setTimeout(r,90));return state();},click:async i=>{actions.push(i);if(i===3)yaw=pitch=0;if(i===4)yaw+=5;if(i===5)yaw-=5;if(i===6)pitch+=5;if(i===7)pitch-=5;if(i===2){if(phase==='start'){phase='running';await writeFile(join(out,'native_current.json'),JSON.stringify({...sample,utc:Date.now()/1000,time_s:late?6:3.2}));}else if(phase==='running')phase='exit';else if(phase==='exit')phase='stopped';}}};
 try{const result=await runningExit(tab,out,identity);await assert.rejects(runningExit(tab,out,identity),/one_attempt_only/);return {result,actions,record:JSON.parse(await readFile(join(out,'running_exit_batch.json'),'utf8'))};}finally{await rm(d,{recursive:true,force:true});}
}
test('single_START_then_qualified_EXIT_dwell_oneConfirm_within_bound',async()=>{const r=await driverFixture(false);assert.equal(r.result.error,null);assert.equal(r.result.gate_qualified,true);assert.equal(r.actions.filter(x=>x===1).length,3);assert.equal(r.actions.filter(x=>x===2).length,3);assert.ok(r.result.exit_elapsed_ms<=3250);});
test('unqualified_margin_stops_before_EXIT_no_retry_or_secondSTART',async()=>{const r=await driverFixture(true);assert.equal(r.result.error,'insufficient_margin');assert.deepEqual(r.actions,[1,2]);assert.equal(r.result.exit_elapsed_ms,null);});
