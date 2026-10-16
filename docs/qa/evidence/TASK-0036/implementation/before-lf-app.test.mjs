import test from 'node:test';import assert from 'node:assert/strict';
import {ParticipantApp,developmentDiagnostics} from '../app.js';import {COPY} from '../copy.js';
import {InterfaceClient} from '../client.js';
import {WssTransport} from '../../xr_gateway/wss_transport.js';
const controlStatus={connected:true,scenarioLoaded:false,ready:false,running:false,completed:false,aborted:false,startAllowed:false,resetAllowed:false,prepareAllowed:false,preparing:false,selected_id:null,reason:'invalid_state'};
async function flushControl(){for(let n=0;n<12;n++)await Promise.resolve();}
async function controlFixture(run,{enabled=true,callback=null}={}){
 const original={setTimeout:globalThis.setTimeout,clearTimeout:globalThis.clearTimeout};
 const deadlines=new Map(),sockets=[],records=[],polls=new Set();let sequence=0;
 globalThis.setTimeout=(fn,ms)=>{assert.equal(ms,3000);const key={};deadlines.set(key,fn);return key;};
 globalThis.clearTimeout=key=>deadlines.delete(key);
 class Socket{
  constructor(url,protocol){this.url=url;this.protocol=protocol;this.readyState=0;this.sent=[];sockets.push(this);}
  open(){this.readyState=1;this.onopen?.();}
  send(raw){this.sent.push(JSON.parse(raw));}
  close(){this.readyState=3;}
  reply(payload,type='result',changes={}){const request=this.sent.at(-1);this.onmessage?.({data:JSON.stringify({version:4,type,client_id:request.client_id,session_id:'a'.repeat(32),request_id:request.request_id,sequence:++sequence,payload,...changes})});}
 }
 const client=new InterfaceClient({endpoint:'wss://localhost/xr-control',clientId:'xr-client',grant:'G'.repeat(43),WebSocketClass:Socket,onControlDiagnostic:enabled?(callback||((record)=>records.push(record))):undefined});
 const app=new ParticipantApp({client,interaction:{cancel(){},source(){return {look:'head',hand:'hand'};}},view:{session:null,streaming:false,async leave(){}},setTimer:fn=>(polls.add(fn),fn),clearTimer:fn=>polls.delete(fn)});
 const hello=async(commands=['status','catalog'])=>{const socket=sockets.at(-1);socket.open();socket.reply({version:4,commands,host_revision:1,status:controlStatus});await flushControl();return socket;};
 const status=async socket=>{socket.reply({outcome:'status',host_revision:1,status:controlStatus});await flushControl();};
 const catalog=async socket=>{socket.reply({entries:[{id:'demo',label:'Demo'}],next_cursor:null,host_revision:1});await flushControl();};
 try{await run({client,app,sockets,records,deadlines,polls,Socket,hello,status,catalog});}
 finally{await app.dispose();globalThis.setTimeout=original.setTimeout;globalThis.clearTimeout=original.clearTimeout;assert.equal(deadlines.size,0);assert.equal(polls.size,0);}
}

const selectedStatus={...controlStatus,scenarioLoaded:true,selected_id:'demo',prepareAllowed:true,reason:'stale'};
const readyStatus={...selectedStatus,ready:true,startAllowed:true,resetAllowed:true,reason:'none'};
async function pollFixture(run){
 await controlFixture(async context=>{
  const {app,client,hello,status,catalog,polls,sockets}=context;
  const pending=app.connect(),socket=await hello(['status','catalog','PREPARE','START']);await status(socket);await catalog(socket);await pending;
  app.view.session={};app.view.streaming=true;
  const respond=async(socket,value=selectedStatus,revision=1)=>{assert.equal(socket.sent.at(-1).type,'status');socket.reply({outcome:'status',host_revision:revision,status:value});await flushControl();};
  const initial=client.refresh();await respond(socket);await initial;
  const tick=()=>{assert.equal(polls.size,1);[...polls][0]();};
  const renew=()=>{client.sequence=240;tick();assert.equal(sockets.length,2);return sockets.at(-1);};
  await run({...context,respond,tick,renew});
 });
}

test('poll_renewal_success_preserves_feedback_polling_and_disabled_state',async()=>{
 await pollFixture(async({app,client,polls,sockets,hello,respond,tick,renew})=>{
  const timer=[...polls][0],socket=renew();
  assert.equal(client.status.connected,false);assert.ok(app.content().buttons.filter(row=>row.id!=='exit').every(row=>row.disabled));
  const provisionalFeedback=app.feedback,provisionalTimers=polls.size;
  timer();timer();assert.equal(sockets.length,2);assert.equal(socket.sent.length,0);
  await hello(['status','catalog','PREPARE','START']);await respond(socket);
  assert.equal(client.status.connected,true);assert.equal(app.feedback,'','successful renewal must not retain lost feedback');
  assert.equal(provisionalFeedback,'','planned renewal must not latch lost feedback');assert.equal(provisionalTimers,1);assert.deepEqual([...polls],[timer]);
  assert.deepEqual(socket.sent.map(row=>row.type),['hello','status']);
  tick();tick();assert.deepEqual(socket.sent.map(row=>row.type),['hello','status','status']);await respond(socket,readyStatus);
  assert.equal(app.content().title,COPY.ready);assert.equal(polls.size,1);assert.ok(!sockets.flatMap(row=>row.sent).some(row=>row.type==='START'));
 });
});

test('poll_terminal_failure_preserves_lost_feedback_and_stops_once',async()=>{
 for(const failure of ['hello_rejected','timeout','status_timeout','status_rejected','error','close','disconnected'])await pollFixture(async({app,client,polls,sockets,deadlines,hello,respond,renew})=>{
  const socket=renew(),timer=[...polls][0];let stops=0;const clear=app.clearTimer;app.clearTimer=token=>{stops++;clear(token);};
  if(failure==='hello_rejected'){socket.open();socket.reply({code:'unauthorized',host_revision:1,status:controlStatus},'error');}
  else if(failure==='timeout'){assert.equal(deadlines.size,1);[...deadlines.values()][0]();}
  else if(failure==='status_timeout'){await hello(['status','catalog']);assert.equal(deadlines.size,1);[...deadlines.values()][0]();}
  else if(failure==='status_rejected'){await hello(['status','catalog']);socket.reply({code:'expired',host_revision:1,status:{...controlStatus,connected:false}},'error');}
  else if(failure==='error')socket.onerror();
  else if(failure==='close')socket.onclose({code:1006});
  else{await hello(['status','catalog']);await respond(socket,{...selectedStatus,connected:false,prepareAllowed:false});}
  await flushControl();assert.equal(app.feedback,COPY.disconnected);assert.equal(polls.size,0);assert.equal(stops,1);
  assert.ok(app.content().buttons.filter(row=>row.id!=='exit').every(row=>row.disabled));
  timer();await flushControl();assert.equal(sockets.length,2);assert.equal(stops,1);assert.equal(polls.size,0);
  // Task 9 clears only obsolete loss feedback on authoritative recovery; polling remains stopped.
  if(client.sessionId){const request=client.refresh();await respond(socket);await request;assert.equal(app.feedback,'');assert.equal(polls.size,0);assert.equal(stops,1);}
 });
});

test('poll_renewal_prepare_pending_and_authoritative_outcomes',async()=>{
 for(const outcome of ['accepted','rejected','audit_failed','unknown'])await pollFixture(async({app,client,polls,sockets,hello,respond,renew})=>{
  const socket=renew();await hello(['status','catalog','PREPARE']);await respond(socket);
  app.view.session=null;app.view.streaming=false;const prepare=app.perform('prepare');await respond(socket);
  assert.equal(socket.sent.at(-1).type,'PREPARE');assert.equal(app.feedback,'');assert.equal(app.busy,true);
  assert.ok(app.content().buttons.every(row=>row.disabled));assert.equal(client.status.ready,false);
  if(outcome==='unknown')socket.onclose({code:1006});
  else socket.reply({command:'PREPARE',accepted:outcome!=='rejected',resulting_state:outcome==='rejected'?'IDLE':'READY',reason:outcome==='rejected'?'not_ready':outcome==='audit_failed'?'audit_failed':'none',audit:outcome==='audit_failed'?'failed':'durable',host_revision:2,status:outcome==='rejected'?selectedStatus:readyStatus});
  await prepare;
  const expected={accepted:'',rejected:COPY.selection_rejected,audit_failed:COPY.audit_failed,unknown:COPY.unknown_result};
  assert.equal(app.feedback,expected[outcome]);assert.equal(client.uncertain,['audit_failed','unknown'].includes(outcome));
  if(outcome==='accepted'){assert.equal(app.content().title,COPY.ready);assert.equal(client.status.ready,true);assert.equal(polls.size,1);}
  if(client.uncertain)assert.ok(app.content().buttons.filter(row=>row.id!=='exit').every(row=>row.disabled));
  assert.equal(sockets.flatMap(row=>row.sent).filter(row=>row.type==='PREPARE').length,1);assert.ok(!sockets.flatMap(row=>row.sent).some(row=>row.type==='START'));
 });
});

test('poll_stale_revision_cleanup_and_explicit_reconnect_are_owned',async()=>{
 await pollFixture(async({app,client,hello,respond,renew})=>{
  app.modal='start';app.modalRevision=client.hostRevision;const socket=renew();
  await hello(['status','catalog','PREPARE']);await respond(socket,selectedStatus,2);
  assert.equal(app.modal,null);assert.equal(app.feedback,COPY.stale_selection);assert.equal(client.status.startAllowed,false);
  assert.equal(app.content().buttons.find(row=>row.id==='start').disabled,true);
 });
 for(const operation of ['dispose','stop','reconnect'])await pollFixture(async({app,polls,sockets,hello,status,catalog,renew})=>{
  const timer=[...polls][0];renew();let renders=0;app.render=()=>{renders++;};
  if(operation==='dispose'){await app.dispose();const count=renders;await flushControl();timer();await flushControl();assert.equal(renders,count);assert.equal(polls.size,0);}
  else if(operation==='stop'){app.stopPolling();const count=renders;sockets.at(-1).onclose({code:1006});await flushControl();assert.equal(renders,count+1,'only immediate authoritative onStatus may paint');assert.equal(polls.size,0);}
  else{const pending=app.connect();await flushControl();const socket=await hello();await status(socket);await catalog(socket);await pending;
   assert.equal(app.feedback,'');assert.equal(polls.size,1);assert.equal(sockets.length,3);const requests=socket.sent.length;
   timer();await flushControl();assert.equal(socket.sent.length,requests,'retired timer cannot start a new read');}
  assert.ok(!sockets.flatMap(row=>row.sent).some(row=>row.type==='START'));
 });
});

test('control_connect_integration_hello_status_catalog_success',async()=>{
 await controlFixture(async({app,client,records,sockets,polls,hello,status,catalog})=>{
  const pending=app.connect(),socket=await hello();await status(socket);await catalog(socket);await pending;
  assert.deepEqual(socket.sent.map(row=>row.type),['hello','status','catalog']);assert.equal(app.feedback,'');assert.equal(app.entries.length,1);assert.equal(polls.size,1);
  assert.deepEqual(records.map(row=>[row.phase,row.event]),[['socket','open'],['hello','result'],['status','result'],['catalog','result']]);
  assert.equal(records[1].status_reason,'invalid_state');assert.equal(records[2].ready,false);assert.equal(records[3].catalog_count,1);
  const refresh=client.refresh();await status(socket);await refresh;assert.equal(records.length,4,'polling is silent');
  const page=client.request('catalog',{cursor:0});await catalog(socket);await page;assert.equal(records.length,4,'pagination is silent');assert.equal(sockets.length,1);
 });
});
test('control_connect_integration_distinguishes_server_expired_and_request_timeout',async()=>{
 for(const phase of ['status','catalog'])for(const timeout of [false,true])await controlFixture(async({app,records,deadlines,hello,status})=>{
  const pending=app.connect(),socket=await hello();if(phase==='catalog')await status(socket);
  assert.equal(socket.sent.at(-1).type,phase);
  if(timeout){assert.equal(deadlines.size,1);[...deadlines.values()][0]();}
  else socket.reply({code:'expired',host_revision:1,status:controlStatus},'error');
  await pending;
  const row=records.at(-1);assert.equal(row.phase,phase);assert.equal(row.event,timeout?'request_timeout':'server_rejected');assert.equal(row.code,'expired');
  assert.equal(app.feedback,COPY.simulator_unavailable);assert.equal(app.entries.length,0);
 });
 await controlFixture(async({app,records,deadlines})=>{const pending=app.connect();[...deadlines.values()][0]();await pending;assert.equal(records.at(-1).event,'connect_timeout');});
});
test('control_connect_integration_distinguishes_prehello_close_and_validation_failure',async()=>{
 await controlFixture(async({app,sockets,records})=>{const pending=app.connect();sockets[0].onclose({code:1008,reason:'SECRET-grant-cookie-url'});await pending;assert.equal(records[0].phase,'socket');assert.equal(records[0].event,'socket_close');assert.equal(records[0].close_code,1008);assert.equal(records[0].code,'unavailable');assert.equal(app.feedback,COPY.simulator_unavailable);});
 await controlFixture(async({app,sockets,records})=>{const pending=app.connect();sockets[0].open();sockets[0].reply({code:'unauthorized',host_revision:1,status:controlStatus},'error');await pending;assert.equal(records.at(-1).event,'server_rejected');assert.equal(records.at(-1).code,'unauthorized');assert.equal(app.feedback,COPY.simulator_unavailable);});
 for(const replay of [false,true])await controlFixture(async({app,records,hello})=>{
  const pending=app.connect(),socket=await hello();
  if(replay)socket.reply({outcome:'status',host_revision:1,status:controlStatus},'result',{sequence:1});
  else socket.onmessage({data:'SECRET-invalid-frame'});
  await pending;assert.equal(records.at(-1).event,'validation_failed');assert.equal(records.at(-1).phase,'socket');assert.equal(records.at(-1).code,'invalid');assert.equal(app.feedback,COPY.simulator_unavailable);
 });
});
test('control_diagnostics_preserve_generation_disposal_and_legacy_defaults',async()=>{
 for(const kind of ['status','catalog','PREPARE'])await controlFixture(async({app,client,records,hello,status,catalog})=>{
  const pending=app.connect(),socket=await hello(['status','catalog','PREPARE']);await status(socket);await catalog(socket);await pending;
  const before=records.length,request=client.request(kind,kind==='catalog'?{cursor:0}:kind==='PREPARE'?{host_revision:1}:{}),rejection=assert.rejects(request,/invalid/);
  socket.reply(kind==='status'?{entries:[],next_cursor:null,host_revision:1}:{outcome:'status',host_revision:1,status:controlStatus});
  await rejection;assert.equal(records.length,before,'recognized later reads and mutations stay silent even when validation fails');
 });
 await controlFixture(async({app,sockets,records})=>{const pending=app.connect();sockets[0].send=()=>{throw Error('SECRET-send');};sockets[0].open();await pending;assert.equal(records.at(-1).event,'local_rejected');assert.equal(records.at(-1).phase,'hello');assert.equal(records.at(-1).code,'OTHER');assert.equal(app.feedback,COPY.simulator_unavailable);});
 await controlFixture(async({app,client,records,hello,status,catalog,sockets,polls})=>{
  let stale;
  for(let generation=0;generation<8;generation++){
   const start=records.length,pending=app.connect(),socket=await hello();await status(socket);await catalog(socket);await pending;
   if(stale){const before=records.length;stale({code:1006});assert.equal(records.length,before);assert.ok(client.sessionId);}
   stale=socket.onclose;assert.ok(records.length-start<=12);assert.equal(polls.size,1);
  }
  assert.equal(records.length,24);assert.equal(sockets.length,8);await app.dispose();stale({code:1006});assert.equal(records.length,24);
 });
 let invoked=0;
 await controlFixture(async({app,hello,status,catalog})=>{for(let n=0;n<8;n++){const pending=app.connect(),socket=await hello();await status(socket);await catalog(socket);await pending;assert.equal(app.feedback,'');}},{callback:()=>{invoked++;throw Error('SECRET-sink');}});
 assert.equal(invoked,24,'throwing callbacks still consume lifetime budget');
 await controlFixture(async({Socket,records})=>{
  for(const version of [1,2,3]){
   const client=new WssTransport({endpoint:'wss://localhost/xr-control',clientId:'xr-client',grant:'G'.repeat(43),WebSocketClass:Socket,protocolVersion:version,onControlDiagnostic:row=>records.push(row)});
   const pending=client.connect();
   client.socket.onclose();await assert.rejects(pending,/unavailable/);client.dispose();
  }
  assert.equal(records.length,0);
 });
});
test('control_diagnostics_are_exact_bounded_development_only_and_redacted',async()=>{
 await controlFixture(async({app,records,hello,status,catalog})=>{const pending=app.connect(),socket=await hello();await status(socket);await catalog(socket);await pending;assert.equal(records.length,0);},{enabled:false});
 const original=console.info,output=[],secret='SECRET-cookie-grant-origin-options';let reads=0;
 try{
  console.info=line=>output.push(line);const sink=developmentDiagnostics(true);
  const record={kind:'control',phase:'socket',event:'socket_close',code:'unavailable',close_code:1006,version:4,elapsed_ms:15,connected:false,status_reason:null,ready:null,catalog_count:null};
  const accessor={...record};Object.defineProperty(accessor,'code',{get(){reads++;throw Error(secret);}});
  for(const bad of [accessor,{...record,secret},{...record,close_code:secret},{...record,code:secret},{...record,elapsed_ms:15001},{...record,version:3},{...record,catalog_count:3},{...record,status_reason:secret}])sink(bad);
  assert.equal(reads,0);assert.equal(output.length,0);
  for(let n=0;n<30;n++)sink(record);assert.equal(output.length,24);
  for(const line of output){assert.ok(line.startsWith('XRControl outcome '));assert.ok(Buffer.byteLength(line)<=512);assert.deepEqual(JSON.parse(line.slice(18)),record);}
  assert.ok(!JSON.stringify(output).includes(secret));
 }finally{console.info=original;}
});
function fixture(){
 const calls=[],client={status:{reason:'none',connected:true,running:false,completed:false,prepareAllowed:true,startAllowed:true,resetAllowed:true},sessionId:'s',hostRevision:1,uncertain:false,
 async connect(){calls.push('connect');this.sessionId='s';},async refresh(){calls.push('status');},async catalog(){return {entries:[{id:'demo',label:'Demo'}],next_cursor:null};},
 async mutate(command,id){calls.push([command,id]);if(command==='START')this.status.running=true;if(command==='ABORT'||command==='RESET'){this.status.running=false;this.sessionId=null;}return {accepted:true,audit:'durable'};},dispose(){calls.push('dispose');}};
 const input={cancel(){calls.push('cancel');},source(){return {look:'head',hand:'hand'};}},view={session:null,streaming:false,async leave(){calls.push('leave');}};
 const timers=new Set();const app=new ParticipantApp({client,interaction:input,view,setTimer:fn=>(timers.add(fn),fn),clearTimer:fn=>timers.delete(fn)});return {app,client,calls,timers};
}
test('legacy_command_helpers_preserve_authoritative_v4_outcomes',async()=>{const {app,client,calls}=fixture();await app.connect();await app.perform('select:demo');await app.perform('prepare');app.modal='start';app.modalRevision=client.hostRevision;assert.equal(calls.filter(x=>Array.isArray(x)&&x[0]==='START').length,0);await app.activate('confirm');assert.deepEqual(calls.filter(Array.isArray),[['select','demo'],['PREPARE',null],['START',null]]);assert.equal(app.content().title,COPY.running);client.status.running=false;client.status.completed=true;assert.equal(app.content().title,COPY.complete);await app.dispose();});
test('rejected_or_uncertain_mutation_never_retries_or_claims_success',async()=>{const {app,client,calls}=fixture();client.mutate=async command=>{calls.push(command);client.uncertain=true;throw Error('private/path');};await app.perform('start');assert.equal(app.feedback,COPY.unknown_result);assert.equal(calls.filter(x=>x==='START').length,1);assert.ok(app.content().buttons.filter(x=>x.id!=='exit').every(x=>x.disabled));await app.connect();assert.equal(client.uncertain,true);assert.equal(calls.filter(x=>x==='START').length,1);await app.dispose();});
test('approved_exit_running_and_completed_paths_are_exact',async()=>{const a=fixture();a.client.status.running=true;await a.app.activate('exit');await a.app.activate('cancel');assert.equal(a.calls.filter(Array.isArray).length,0);await a.app.activate('exit');await a.app.activate('confirm');assert.deepEqual(a.calls.filter(Array.isArray),[['ABORT',null]]);assert.ok(a.calls.indexOf('connect')>a.calls.findIndex(Array.isArray));assert.equal(a.app.closed,true);assert.equal(a.app.feedback,COPY.stopped);const b=fixture();b.client.status.completed=true;await b.app.perform('exit');assert.equal(b.calls.filter(Array.isArray).length,0);const c=fixture();c.client.status.running=true;c.client.mutate=async()=>({accepted:false,audit:'durable'});await c.app.perform('exit');assert.equal(c.app.closed,false);assert.equal(c.app.feedback,COPY.stop_unconfirmed);const unavailable=fixture();unavailable.client.status.reason='unavailable';await unavailable.app.perform('exit');assert.equal(unavailable.app.closed,false);assert.equal(unavailable.app.feedback,COPY.stop_unconfirmed);assert.equal(unavailable.calls.filter(Array.isArray).length,0);});
test('reconnect_reset_and_read_budget_never_auto_start',async()=>{const {app,calls,timers}=fixture();await app.connect();await app.connect();assert.equal(timers.size,1);await app.perform('reset');assert.deepEqual(calls.filter(Array.isArray),[['RESET',null]]);await app.dispose();assert.equal(timers.size,0);
 const delayed=fixture();let finish;delayed.client.connect=()=>new Promise(resolve=>{finish=resolve;});const pending=delayed.app.connect();await delayed.app.dispose();finish();await pending;assert.equal(delayed.timers.size,0);assert.deepEqual(delayed.app.entries,[]);
 const stale=fixture();stale.app.modal='start';stale.app.modalRevision=stale.client.hostRevision;stale.client.hostRevision++;stale.client.onStatus();assert.equal(stale.app.modal,null);assert.equal(stale.app.feedback,COPY.stale_selection);await stale.app.activate('confirm');assert.equal(stale.calls.filter(Array.isArray).length,0);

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

test('normal_meta_entry_failure_keeps_approved_feedback_and_development_only_console_diagnostic',async()=>{
 const globalKeys=['document','window','navigator','location','CloudXR','fetch','setInterval','clearInterval'];
 const originals=new Map(globalKeys.map(key=>[key,Object.getOwnPropertyDescriptor(globalThis,key)]));
 const originalInfo=console.info,methods={connect:InterfaceClient.prototype.connect,catalog:InterfaceClient.prototype.catalog};
 try{
  for(const [index,enabled,throwing,name] of [[0,false,false,'NotSupportedError'],[1,true,false,'SecurityError'],[2,true,true,'NotAllowedError']]){
   const events=new Map(),nodes=new Map(),output=[],timers=new Set(),requests=[];
   const node=()=>({textContent:'',disabled:false,hidden:true,children:[],addEventListener(type,fn){this[type]=fn;},replaceChildren(...children){this.children=children;},append(child){this.children.push(child);},setAttribute(){}});
   for(const selector of ['#participant','#controls','#status','canvas','#connect','#enter','#sources','#catalog'])nodes.set(selector,node());
   const set=(key,value)=>Object.defineProperty(globalThis,key,{configurable:true,writable:true,value});
   set('document',{querySelector:selector=>nodes.get(selector),createElement:type=>{assert.notEqual(type,'script','normal Meta route must not load IWER');return node();}});
   set('window',{addEventListener:(type,fn)=>events.set(type,fn)});
   set('location',{search:'',origin:'https://localhost'});
   const error=Object.assign(Error('SECRET-grant-options-url'),{name,stack:'SECRET-stack'});
   set('navigator',{xr:{requestSession(...args){requests.push(args);return Promise.reject(error);}}});
   set('CloudXR',{createSession(){assert.fail('no SDK session after denied XR request');}});
   set('fetch',async()=>new Response(JSON.stringify({clientId:'xr-client',endpoint:'wss://localhost/xr-control',grant:'A'.repeat(43),media:{secret:'SECRET-options'},development_enabled:enabled})));
   set('setInterval',fn=>{timers.add(fn);return fn;});set('clearInterval',fn=>timers.delete(fn));
   console.info=(...args)=>{output.push(args);if(throwing)throw Error('SECRET-sink');};
   InterfaceClient.prototype.connect=async function(){this.sessionId='s';this.status={connected:true,reason:'none',running:false};};
   InterfaceClient.prototype.catalog=async()=>({entries:[{id:'demo',label:'Demo'}],next_cursor:null});
   // Import the real mount path in this isolated DOM fixture; use its actual
   // registered Connect/Enter handlers rather than copying the catch behavior.
   await import(`../app.js?repair05-mount=${index}`);
   await nodes.get('#connect').click();assert.equal(nodes.get('#status').textContent,COPY.choose);
   const pending=nodes.get('#enter').click();
   assert.deepEqual(requests,[['immersive-vr',{requiredFeatures:['local','hand-tracking']}]]);
   await pending;
   assert.equal(nodes.get('#status').textContent,name==='NotAllowedError'?COPY.permission_denied:COPY.xr_unavailable);
   assert.equal(nodes.get('#enter').disabled,false);assert.equal(requests.length,1);
   assert.equal(output.length,enabled?1:0);
   if(enabled){assert.equal(output[0].length,1);assert.ok(output[0][0].startsWith('XRView failure '));
    assert.deepEqual(JSON.parse(output[0][0].slice('XRView failure '.length)),{stage:'request_session',error_name:name,session_created:false,sdk_factory_present:true,cleanup_error_name:null});}
   assert.ok(!JSON.stringify(output).includes('SECRET'));
   events.get('pagehide')();await Promise.resolve();assert.equal(timers.size,0);
  }
 }finally{
  console.info=originalInfo;Object.assign(InterfaceClient.prototype,methods);
  for(const [key,descriptor] of originals){if(descriptor)Object.defineProperty(globalThis,key,descriptor);else delete globalThis[key];}
 }
});

test('development_renderer_stage_is_bounded_redacted_and_silent_by_default',()=>{
 const original=console.info,output=[],secret='SECRET-message-stack-options';let reads=0;
 try{
  console.info=(...args)=>output.push(args);
  for(const enabled of [undefined,false,0,1,'true',{},null])assert.equal(developmentDiagnostics(enabled),undefined);
  const sink=developmentDiagnostics(true);
  for(const error_code of ['RENDERER_INIT','OTHER']){
   const record=Object.freeze({kind:'sdk_factory',error_code});sink(record);
   const args=output.at(-1);assert.equal(args.length,1);assert.equal(typeof args[0],'string');
   assert.ok(args[0].startsWith('XRView failure '));assert.deepEqual(JSON.parse(args[0].slice(15)),record);
   assert.ok(Buffer.byteLength(args[0],'utf8')<=512);
  }
  const accessor={kind:'sdk_factory'};Object.defineProperty(accessor,'error_code',{get(){reads++;throw Error(secret);}});
  for(const bad of [accessor,{kind:'sdk_factory'},{kind:'other',error_code:'OTHER'},
   {kind:'sdk_factory',error_code:secret},{kind:'sdk_factory',error_code:{secret}},
   {kind:'sdk_factory',error_code:'OTHER',message:secret},
   {kind:'sdk_factory',error_code:'OTHER',[Symbol(secret)]:true},
   {kind:'sdk_factory',error_code:'OTHER',toJSON(){reads++;return secret;}},
   new Proxy({},{ownKeys(){throw Error(secret);}})])assert.doesNotThrow(()=>sink(bad));
  assert.equal(reads,0);assert.equal(output.length,2);assert.ok(!JSON.stringify(output).includes(secret));
  console.info=()=>{throw Error(secret);};assert.doesNotThrow(()=>sink({kind:'sdk_factory',error_code:'OTHER'}));
 }finally{console.info=original;}
});

test('development_diagnostic_string_is_inspectable_bounded_silent_and_not_generic',()=>{
 const original=console.info,output=[],secret='SECRET-grant-url-options-stack';
 const event=Object.freeze({event:'view_loss',trigger:'sdk_stream_stopped',error_present:true,error_name:'Error',
  code:0,reason_code:4294967295,sdk_state:'Disconnected',stream_started:true,session_created:true,cleanup:'pending',cleanup_error_name:null});
 try{
  console.info=(...args)=>output.push(args);
  for(const enabled of [undefined,false,0,1,'true',{},null])assert.equal(developmentDiagnostics(enabled),undefined);
  const sink=developmentDiagnostics(true);sink(event);
  assert.equal(output.length,1);assert.equal(output[0].length,1);assert.equal(typeof output[0][0],'string');
  assert.ok(output[0][0].startsWith('XRView failure '));assert.deepEqual(JSON.parse(output[0][0].slice(15)),event);
  assert.ok(Buffer.byteLength(output[0][0],'utf8')<=512);
  let getterReads=0;const getter={...event};Object.defineProperty(getter,'code',{get(){getterReads++;throw Error(secret);}});
  const malformed=[null,secret,[],{...event,extra:secret},{...event,code:{secret}},
   {...event,code:'0'},{...event,reason_code:NaN},{...event,code:4294967296},{...event,error_name:secret.repeat(1000)},
   {...event,sdk_state:{secret}},{...event,stream_started:1},{...event,trigger:secret},
   {...event,event:'stream_started'},{...event,cleanup:'complete'},getter,
   new Proxy(event,{ownKeys(){throw Error(secret);}}),{...event,[Symbol(secret)]:true}];
  for(const record of malformed)assert.doesNotThrow(()=>sink(record));
  assert.equal(getterReads,0);assert.equal(output.length,1);assert.ok(!JSON.stringify(output).includes(secret));
  sink({...event,event:'loss_cleanup',cleanup:'failed',cleanup_error_name:'TypeError'});
  assert.equal(output.length,2);assert.equal(JSON.parse(output[1][0].slice(15)).cleanup_error_name,'TypeError');
  console.info=()=>{throw Error(secret);};assert.doesNotThrow(()=>sink(event));
 }finally{console.info=original;}
});
