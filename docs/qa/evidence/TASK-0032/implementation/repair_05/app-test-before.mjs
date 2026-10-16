import test from 'node:test';import assert from 'node:assert/strict';
import {ParticipantApp} from '../app.js';import {COPY} from '../copy.js';
function fixture(){
 const calls=[],client={status:{reason:'none',connected:true,running:false,completed:false,prepareAllowed:true,startAllowed:true,resetAllowed:true},sessionId:'s',hostRevision:1,uncertain:false,
 async connect(){calls.push('connect');this.sessionId='s';},async refresh(){calls.push('status');},async catalog(){return {entries:[{id:'demo',label:'Demo'}],next_cursor:null};},
 async mutate(command,id){calls.push([command,id]);if(command==='START')this.status.running=true;if(command==='ABORT'||command==='RESET'){this.status.running=false;this.sessionId=null;}return {accepted:true,audit:'durable'};},dispose(){calls.push('dispose');}};
 const input={cancel(){calls.push('cancel');},source(){return {look:'head',hand:'hand'};}},view={session:{},streaming:true,async leave(){calls.push('leave');}};
 const timers=new Set();const app=new ParticipantApp({client,interaction:input,view,setTimer:fn=>(timers.add(fn),fn),clearTimer:fn=>timers.delete(fn)});return {app,client,calls,timers};
}
test('confirmed_selection_prepare_start_uses_authoritative_v4',async()=>{const {app,client,calls}=fixture();await app.connect();await app.activate('select:demo');await app.activate('prepare');await app.activate('start');assert.equal(calls.filter(x=>Array.isArray(x)&&x[0]==='START').length,0);await app.activate('confirm');assert.deepEqual(calls.filter(Array.isArray),[['select','demo'],['PREPARE',null],['START',null]]);assert.equal(app.content().title,COPY.running);client.status.running=false;client.status.completed=true;assert.equal(app.content().title,COPY.complete);await app.dispose();});
test('rejected_or_uncertain_mutation_never_retries_or_claims_success',async()=>{const {app,client,calls}=fixture();client.mutate=async command=>{calls.push(command);client.uncertain=true;throw Error('private/path');};await app.perform('start');assert.equal(app.feedback,COPY.unknown_result);assert.equal(calls.filter(x=>x==='START').length,1);assert.ok(app.content().buttons.filter(x=>x.id!=='exit').every(x=>x.disabled));await app.connect();assert.equal(client.uncertain,true);assert.equal(calls.filter(x=>x==='START').length,1);await app.dispose();});
test('approved_exit_running_and_completed_paths_are_exact',async()=>{const a=fixture();a.client.status.running=true;await a.app.activate('exit');await a.app.activate('cancel');assert.equal(a.calls.filter(Array.isArray).length,0);await a.app.activate('exit');await a.app.activate('confirm');assert.deepEqual(a.calls.filter(Array.isArray),[['ABORT',null]]);assert.ok(a.calls.indexOf('connect')>a.calls.findIndex(Array.isArray));assert.equal(a.app.closed,true);assert.equal(a.app.feedback,COPY.stopped);const b=fixture();b.client.status.completed=true;await b.app.perform('exit');assert.equal(b.calls.filter(Array.isArray).length,0);const c=fixture();c.client.status.running=true;c.client.mutate=async()=>({accepted:false,audit:'durable'});await c.app.perform('exit');assert.equal(c.app.closed,false);assert.equal(c.app.feedback,COPY.stop_unconfirmed);const unavailable=fixture();unavailable.client.status.reason='unavailable';await unavailable.app.perform('exit');assert.equal(unavailable.app.closed,false);assert.equal(unavailable.app.feedback,COPY.stop_unconfirmed);assert.equal(unavailable.calls.filter(Array.isArray).length,0);});
test('reconnect_reset_and_read_budget_never_auto_start',async()=>{const {app,calls,timers}=fixture();await app.connect();await app.connect();assert.equal(timers.size,1);await app.activate('reset');await app.activate('confirm');assert.deepEqual(calls.filter(Array.isArray),[['RESET',null]]);await app.dispose();assert.equal(timers.size,0);
 const delayed=fixture();let finish;delayed.client.connect=()=>new Promise(resolve=>{finish=resolve;});const pending=delayed.app.connect();await delayed.app.dispose();finish();await pending;assert.equal(delayed.timers.size,0);assert.deepEqual(delayed.app.entries,[]);
 const stale=fixture();await stale.app.activate('start');stale.client.hostRevision++;stale.client.onStatus();assert.equal(stale.app.modal,null);assert.equal(stale.app.feedback,COPY.stale_selection);await stale.app.activate('confirm');assert.equal(stale.calls.filter(Array.isArray).length,0);

 // The browser defaults require their global receiver; permissive injected
 // timer arrows and Node's native timers cannot detect this contract error.
 const nativeTimers={setInterval:globalThis.setInterval,clearInterval:globalThis.clearInterval};
 const live=new Map(),scheduled=[],cleared=[],defaults=fixture();let defaultApp;
 try{
  globalThis.setInterval=function(callback,delay){
   assert.equal(this,globalThis,'default setInterval receiver');
   const token={};live.set(token,callback);scheduled.push({token,callback,delay});return token;
  };
  globalThis.clearInterval=function(token){
   assert.equal(this,globalThis,'default clearInterval receiver');
   assert.ok(live.delete(token),'clear the exact live timer token');cleared.push(token);
  };
  defaultApp=new ParticipantApp({client:defaults.client,interaction:defaults.app.interaction,view:defaults.app.view});
  await defaultApp.connect();
  assert.equal(defaultApp.feedback,'','default-timer Connect must succeed');
  assert.deepEqual(defaultApp.entries,[{id:'demo',label:'Demo'}]);
  assert.equal(scheduled.length,1);assert.equal(scheduled[0].delay,1000);
  assert.equal(typeof scheduled[0].callback,'function');
  assert.equal(defaultApp.timer,scheduled[0].token);assert.equal(live.size,1);
  await defaultApp.connect();
  assert.equal(defaultApp.feedback,'');assert.equal(scheduled.length,2);
  assert.deepEqual(cleared,[scheduled[0].token]);assert.equal(live.size,1);
  assert.equal(defaultApp.timer,scheduled[1].token);assert.equal(scheduled[1].delay,1000);
  scheduled[1].callback();await Promise.resolve();
  assert.equal(defaults.calls.filter(call=>call==='status').length,1);
  assert.equal(defaults.calls.filter(Array.isArray).length,0);
  await defaultApp.dispose();
  assert.equal(defaultApp.timer,null);assert.equal(live.size,0);
  assert.deepEqual(cleared,scheduled.map(item=>item.token));
  const afterDispose=defaults.calls.slice();
  for(const {callback} of scheduled)callback();
  await Promise.resolve();assert.deepEqual(defaults.calls,afterDispose);
 }finally{
  try{if(defaultApp&&!defaultApp.closed)await defaultApp.dispose();}
  finally{globalThis.setInterval=nativeTimers.setInterval;globalThis.clearInterval=nativeTimers.clearInterval;}
 }
 // Explicit injection must keep both the supplied identity and the previous
 // ParticipantApp method-call receiver, rather than binding all functions.
 const injected=fixture(),receivers=[],tokens=[];
 function setTimer(callback,delay){receivers.push(this);assert.equal(typeof callback,'function');assert.equal(delay,1000);const token={};tokens.push(token);return token;}
 function clearTimer(token){receivers.push(this);assert.equal(token,tokens.shift());}
 const injectedApp=new ParticipantApp({client:injected.client,interaction:injected.app.interaction,view:injected.app.view,setTimer,clearTimer});
 assert.equal(injectedApp.setTimer,setTimer);assert.equal(injectedApp.clearTimer,clearTimer);
 await injectedApp.connect();await injectedApp.connect();await injectedApp.dispose();
 assert.equal(injectedApp.feedback,'');assert.equal(tokens.length,0);
 assert.equal(receivers.length,4);assert.ok(receivers.every(receiver=>receiver===injectedApp));
});
