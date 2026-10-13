// Fake-Sky ordering/deadline fixtures only; no native UI interaction.
import fs from 'node:fs/promises';import path from 'node:path';import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';import {createQualification} from './qualification.mjs';
import {captureOne,readyAndCapture} from './capture.mjs';
const base=path.join(path.dirname(fileURLToPath(import.meta.url)),'qualification_fixtures');await fs.mkdir(base);
const APP='process:D:\\MetaXR\\MetaXRSimulator.exe';const title='Meta XR Simulator';let passed=0;
async function setup(name,options={}){
 const out=path.join(base,name);await fs.mkdir(out);let now=0,version=0;const events=[];
 const window=()=>({id:++version,app:APP,title});let current;
 const sky={list_windows:async()=>{events.push('list');current=window();return options.ambiguous?[current,{...current,id:999}]:[current];},
 get_window:async input=>{events.push('get');assert.equal(input.id,current.id);return options.mismatch?{...current,id:777}:current;},
 activate_window:async({window:w})=>{events.push('activate');assert.equal(w,current);if(options.activationFailure){options.activationFailure=false;throw Error('fixture focus failure');}},
 get_window_state:async({window:w})=>{events.push('state');return {window:w,screenshots:[{id:'fake',url:'data:image/png;base64,AQ=='}]};}};
 const capture=async args=>{events.push('capture');now+=options.latency??50;args.retainWindow(current);return {file:args.name+'.png',bytes:1};};
 return {out,events,sky,driver:await createQualification({sky,out,capture,clock:()=>now}),advance:x=>{now+=x;}};
}
{
 const s=await setup('ordering');const got=await s.driver.attempt();assert.deepEqual(s.events,['list','get','activate','capture']);assert.equal(got.window.id,1);assert.equal(got.row.usable_timing,true);passed++;
 const second=await s.driver.attempt();assert.equal(second.window.id,2);await assert.rejects(s.driver.attempt());passed++;
}
{
 const s=await setup('recovery',{activationFailure:true});const a=await s.driver.attempt();assert.equal(a.row.usable_timing,false);assert.equal(s.events.includes('capture'),false);
 const b=await s.driver.attempt();assert.equal(b.row.usable_timing,true);assert.equal(b.window.id,2);assert.deepEqual(s.events,['list','get','activate','list','get','activate','capture']);passed++;
}
for(const options of [{ambiguous:true},{mismatch:true}]){
 const s=await setup('identity_'+passed,options);const got=await s.driver.attempt();assert.equal(got.row.usable_timing,false);assert.equal(s.events.includes('activate'),false);passed++;
}
{
 const s=await setup('deadline');s.advance(60000);await assert.rejects(s.driver.attempt());assert.deepEqual(s.events,[]);passed++;
 const slow=await setup('slow_capture',{latency:12001});assert.equal((await slow.driver.attempt()).row.usable_timing,false);passed++;
 const overdue=await setup('overrun',{latency:60001});assert.equal((await overdue.driver.attempt()).row.usable_timing,false);await assert.rejects(overdue.driver.attempt());passed++;
}
{
 const out=path.join(base,'capture_identity');await fs.mkdir(out);const returned={id:123,app:APP,title};let retained;
 const sky={get_window_state:async()=>({window:returned,screenshots:[{id:'fake',url:'data:image/png;base64,AQ=='}]})};
 await captureOne({sky,window:returned,out,name:'qualification_1',remainingBytes:1,retainWindow:w=>{retained=w;}});assert.equal(retained,returned);passed++;
 await assert.rejects(captureOne({sky,window:returned,out,name:'qualification_2',remainingBytes:0}));await assert.rejects(fs.stat(path.join(out,'qualification_2.png')));passed++;
 await fs.writeFile(path.join(out,'run_input.json'),JSON.stringify({run_id:'fake'}));
 const ready={run_id:'fake',ready_to_listen:true,actual_native_cockpit_highway_seen:true,interference_or_mute:false,output_endpoint:'fixture',observed_utc:Date.now()/1000};
 const qualification={actual_native_preview:true,window_id:123,window_app:APP,native_view_identified:'left',observed_utc:Date.now()/1000,capture_gap_practical:true,timing_receipt:'qualification_attempt_1.json'};
 await fs.writeFile(path.join(out,'qualification_attempt_1.json'),JSON.stringify({usable_timing:false,window:returned}));
 await assert.rejects(readyAndCapture({sky,window:returned,out,operatorReady:ready,qualification}));await assert.rejects(fs.stat(path.join(out,'operator_ready.json')));passed++;
}
console.log(JSON.stringify({result:'PASS',cases:passed,provenance:'fake Sky and controlled clock; no runtime or actual pixel proof'}));
