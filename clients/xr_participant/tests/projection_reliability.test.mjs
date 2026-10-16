import test from 'node:test';
import assert from 'node:assert/strict';
import {XRView} from '../media.js';
import {ParticipantApp,mount} from '../app.js';
import {COPY} from '../copy.js';

const flush=()=>new Promise(resolve=>setImmediate(resolve));
function deferred(){let resolve,reject;const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});return {promise,resolve,reject};}
function fixture(){
 const calls=[],sessions=[],medias=[],delegates=[],panels=[],states=[];
 const canvas=new EventTarget(),gl={VIEWPORT:'VIEWPORT',COLOR_WRITEMASK:'COLOR_WRITEMASK',makeXRCompatible:async()=>{},isContextLost:()=>false,getParameter:name=>name==='VIEWPORT'?[0,0,1,1]:name==='COLOR_WRITEMASK'?[true,true,true,true]:null,isEnabled:()=>false};
 for(const name of ['activeTexture','bindTexture','pixelStorei','useProgram','bindVertexArray','bindBuffer','bindFramebuffer','viewport','colorMask','blendFuncSeparate','blendEquationSeparate','enable','disable'])gl[name]=()=>{};
 canvas.getContext=()=>gl;
 const interaction={attach(){calls.push('attach');},cancel(){calls.push('cancel-input');},frame(){},dispose(){calls.push('input-dispose');},source(){return {look:'head',hand:'hand'};}};
 const navigatorObject={xr:{requestSession:async()=>{
  calls.push('request');const session=new EventTarget();sessions.push(session);
  session.requestReferenceSpace=async()=>({});session.updateRenderState=()=>{};
  session.requestAnimationFrame=fn=>{session.frame=fn;calls.push('raf');return 1;};
  session.cancelAnimationFrame=()=>calls.push('cancel-raf');
  session.end=async()=>{calls.push('end');session.dispatchEvent(new Event('end'));};return session;
 }}};
 const sdk={createSession(options,d){delegates.push(d);calls.push('sdk-create');const media={state:'Connecting',connect(){calls.push('connect');},disconnect(){calls.push('disconnect');},sendTrackingStateToServer(){calls.push('tracking');},render(){calls.push('render');}};medias.push(media);return media;}};
 const view=new XRView({canvas,interaction,content:()=>({}),navigatorObject,sdk,origin:'https://localhost',
  Layer:class{},panelFactory:()=>{const panel={dispose(){calls.push('panel-dispose');}};panels.push(panel);return panel;},
  onEnd:()=>calls.push('onEnd'),onLost:()=>calls.push('lost'),onState:state=>states.push(state)});
 const count=name=>calls.filter(x=>x===name).length;
 const start=()=>{medias.at(-1).state='Connected';delegates.at(-1).onStreamStarted();};
 const tick=()=>sessions.at(-1).frame(1,{getViewerPose:()=>null});
 return {view,canvas,gl,interaction,navigatorObject,sdk,calls,sessions,medias,delegates,panels,states,count,start,tick};
}
function mounted({bootstrapObject=async()=>({media:{},development_enabled:false}),fixtureObject=fixture(),search=''}={}){
 const f=fixtureObject,window=new EventTarget(),nodes=new Map(),timers=new Set(),clients=[],apps=[];
 const node=()=>({hidden:false,disabled:false,textContent:'',children:[],listeners:{},addEventListener(type,fn){this.listeners[type]=fn;},replaceChildren(...items){this.children=items;},append(item){this.children.push(item);},setAttribute(){},querySelector(){return node();}});
 for(const name of ['controls','status','connect','enter','exit-xr','reconnect','sources','catalog','developer'])nodes.set('#'+name,node());nodes.set('canvas',f.canvas);
 const document={querySelector:key=>nodes.get(key),createElement:node,head:node()};
 const commands=[];
 class Client{
  constructor(){this.status={connected:false};this.sessionId=null;this.uncertain=false;this.hostRevision=1;clients.push(this);}
  async connect(){commands.push('connect');this.status={connected:true};this.sessionId='authenticated';this.onStatus?.();}
  async catalog(){return {entries:[],next_cursor:null};}
  async refresh(){commands.push('status');}
  async mutate(...args){commands.push(args);throw Error('unexpected trial command');}
  dispose(){commands.push('dispose');this.sessionId=null;}
 }
 class Input{constructor(){return f.interaction;}}
 class View{constructor(options){Object.assign(f.view,{onEnd:options.onEnd,onLost:options.onLost,onState:options.onState,content:options.content});return f.view;}}
 class App extends ParticipantApp{constructor(options){super({...options,setTimer:fn=>(timers.add(fn),fn),clearTimer:fn=>timers.delete(fn)});apps.push(this);}}
 const mounted=mount({document,window,location:{search},bootstrapObject,Client,Input,View,App});
 const click=id=>nodes.get('#'+id).listeners.click();
 const hide=()=>window.dispatchEvent(new Event('pagehide'));
 return {...f,window,nodes,document,timers,clients,apps,commands,click,hide,get app(){return mounted.app;}};
}

test('compatibility_context_loss_restores_before_sdk_creation',async()=>{
 const f=fixture(),compatibility=deferred();let lost=true;f.gl.isContextLost=()=>lost;f.gl.makeXRCompatible=()=>compatibility.promise;
 const pending=f.view.enter({});await flush();const event=new Event('webglcontextlost',{cancelable:true});f.canvas.dispatchEvent(event);
 assert.equal(event.defaultPrevented,true);assert.equal(f.count('lost'),0);assert.equal(f.count('sdk-create'),0);
 lost=false;f.canvas.dispatchEvent(new Event('webglcontextrestored'));compatibility.resolve();await pending;
 f.start();assert.equal(f.view.connectionState(),'Connected');await f.view.leave();assert.equal(f.count('end'),1);
});
test('compatibility_rejection_retires_once',async()=>{
 for(const contextLost of [false,true]){
  const f=fixture();f.gl.makeXRCompatible=async()=>{f.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));if(!contextLost)throw new TypeError('compatibility');};f.gl.isContextLost=()=>contextLost;
  await assert.rejects(f.view.enter({}));await f.view.leave();assert.equal(f.count('end'),1);assert.equal(f.count('sdk-create'),0);assert.equal(f.count('input-dispose'),1);assert.equal(f.view.listeners.length,0);assert.equal(f.view.retiring,false);
 }
});
test('pending_entry_cancel_blocks_new_request_until_retired',async()=>{
 for(const boundary of ['request','compatible','reference']){
  const f=fixture(),gate=deferred(),request=f.navigatorObject.xr.requestSession;let session;
  if(boundary==='request')f.navigatorObject.xr.requestSession=()=>gate.promise;
  if(boundary==='compatible')f.gl.makeXRCompatible=()=>gate.promise;
  if(boundary==='reference')f.navigatorObject.xr.requestSession=async()=>{session=await request();session.requestReferenceSpace=()=>gate.promise;return session;};
  const entering=f.view.enter({}),rejected=assert.rejects(entering);await flush();const retiring=f.view.leave();
  assert.equal(f.view.retiring,true);await assert.rejects(f.view.enter({}));assert.equal(f.count('sdk-create'),0);
  if(boundary==='request')session=await request();gate.resolve(boundary==='request'?session:{});await rejected;await retiring;
  assert.equal(f.count('end'),1);assert.equal(f.view.retiring,false);assert.equal(f.view.listeners.length,0);
  f.navigatorObject.xr.requestSession=request;f.gl.makeXRCompatible=async()=>{};await f.view.enter({});await f.view.leave();assert.equal(f.count('end'),2);
 }
});
test('pending_end_blocks_reentry_and_deduplicates_leave',async()=>{
 const f=fixture(),gate=deferred();await f.view.enter({});f.sessions[0].end=()=>{f.calls.push('end');return gate.promise;};
 const first=f.view.leave(),second=f.view.leave();assert.equal(first,second);await assert.rejects(f.view.enter({}));assert.equal(f.count('request'),1);assert.equal(f.count('end'),1);
 gate.resolve();await first;await f.view.enter({});await f.view.leave();assert.equal(f.count('disconnect'),2);
 for(const synchronous of [false,true]){
  const g=fixture();await g.view.enter({});g.sessions[0].end=()=>{g.calls.push('end');if(synchronous)throw Error('end');return Promise.reject(Error('end'));};
  await assert.rejects(g.view.leave());await assert.rejects(g.view.leave());await assert.rejects(g.view.enter({}));
  assert.equal(g.count('end'),1);assert.equal(g.count('disconnect'),1);assert.equal(g.count('panel-dispose'),1);assert.equal(g.view.state,'retirement_failed');assert.equal(g.view.retiring,true);
 }
 for(const synchronous of [false,true]){
  const g=fixture();await g.view.enter({});const session=g.sessions[0];let removed=0;const remove=session.removeEventListener.bind(session);
  session.removeEventListener=(type,fn)=>{if(type==='end')removed++;remove(type,fn);};
  session.end=()=>{g.calls.push('end');const error=Object.assign(Error('already ended'),{name:'InvalidStateError'});if(synchronous)throw error;return Promise.reject(error);};
  let complete=false;const retirement=g.view.leave().then(()=>{complete=true;});await flush();assert.equal(complete,false);assert.equal(g.view.retiring,true);assert.equal(removed,0);
  session.dispatchEvent(new Event('end'));await retirement;assert.equal(g.view.retiring,false);assert.equal(g.count('end'),1);assert.equal(g.count('disconnect'),1);assert.equal(removed,1);
  await g.view.enter({});session.dispatchEvent(new Event('end'));assert.ok(g.view.session);await g.view.leave();
 }
 const broken=fixture();await broken.view.enter({});const session=broken.sessions[0];session.end=async()=>{throw Object.assign(Error('ended'),{name:'InvalidStateError'});};broken.medias[0].disconnect=()=>{throw Error('local cleanup');};
 const failed=assert.rejects(broken.view.leave(),/local cleanup/);session.dispatchEvent(new Event('end'));await failed;assert.equal(broken.view.retiring,true);
});
test('natural_end_exposes_reconnect_without_trial_commands',async()=>{
 const f=mounted();await f.click('connect');await f.click('enter');f.start();f.sessions[0].dispatchEvent(new Event('end'));await flush();
 assert.equal(f.nodes.get('#reconnect').hidden,false);assert.equal(f.nodes.get('#reconnect').disabled,false);assert.equal(f.nodes.get('#status').textContent,COPY.stream_lost);assert.equal(f.count('end'),0);
 assert.deepEqual(f.commands,['connect']);assert.equal(f.timers.size,1);f.hide();await flush();
});
test('exit_xr_releases_only_media_and_allows_explicit_reentry',async()=>{
 const f=mounted();await f.click('connect');await f.click('enter');f.start();const client=f.app.client,timer=[...f.timers][0];await f.click('exit-xr');
 assert.equal(f.app.client,client);assert.equal([...f.timers][0],timer);assert.deepEqual(f.commands,['connect']);assert.equal(f.nodes.get('#enter').disabled,false);
 for(const name of ['end','disconnect','panel-dispose','input-dispose','cancel-raf'])assert.equal(f.count(name),1,name);
 await f.click('enter');f.start();assert.equal(f.view.connectionState(),'Connected');assert.equal(f.count('request'),2);f.hide();await flush();assert.equal(f.timers.size,0);
});
test('exit_xr_preserves_current_control_loss_and_uncertainty_feedback',async()=>{
 for(const failed of [false,true])for(const timing of ['before','during']){
  for(const feedback of [COPY.disconnected,COPY.unknown_result,COPY.audit_failed,COPY.stop_unconfirmed]){
   const f=mounted();await f.click('connect');await f.click('enter');f.start();
   // Retain a catalog and stale idle status, matching control invalidation after PC START.
   f.app.entries=[{id:'demo',label:'Demo'}];f.app.client.status={connected:true,running:false};
   const ending=deferred();f.sessions[0].end=()=>ending.promise;
   const lose=()=>{if(feedback===COPY.disconnected){f.app.client.status.connected=false;f.app.client.onStatus();}
    else {f.app.client.uncertain=true;f.app.feedback=feedback;f.app.paint();}};
   if(timing==='before')lose();const leaving=f.click('exit-xr');if(timing==='during')lose();
   if(failed)ending.reject(Error('retirement'));else ending.resolve();await leaving;
   assert.equal(f.app.feedback,feedback,`${failed}/${timing}/${feedback}`);assert.equal(f.nodes.get('#status').textContent,feedback);
   assert.equal(f.app.client.uncertain,feedback!==COPY.disconnected);assert.deepEqual(f.commands,['connect']);assert.equal(f.count('request'),1);
   assert.equal(f.view.retiring,failed);assert.equal(f.timers.size,feedback===COPY.disconnected?0:1);f.hide();await flush();
  }
 }
 // Completion must inspect current state even when a status callback has not painted it.
 for(const failed of [false,true])for(const initial of ['',COPY.stream_lost,COPY.xr_unavailable])for(const uncertain of [false,true]){
  const f=mounted();await f.click('connect');await f.click('enter');f.start();const ending=deferred();f.sessions[0].end=()=>ending.promise;
  f.app.feedback=initial;const leaving=f.click('exit-xr');f.app.client.uncertain=uncertain;f.app.client.status.connected=false;
  if(failed)ending.reject(Error('retirement'));else ending.resolve();await leaving;
  assert.equal(f.nodes.get('#status').textContent,uncertain?COPY.unknown_result:COPY.disconnected);assert.deepEqual(f.commands,['connect']);f.hide();await flush();
 }
 // Media-owned feedback clears only with a current healthy control connection.
 for(const failed of [false,true]){
  const f=mounted();await f.click('connect');await f.click('enter');f.start();f.app.feedback=COPY.stream_lost;
  if(failed)f.sessions[0].end=async()=>{throw Error('retirement');};await f.click('exit-xr');
  assert.equal(f.app.feedback,failed?COPY.xr_unavailable:'');assert.deepEqual(f.commands,['connect']);f.hide();await flush();
 }
});
test('two_reconnects_reject_stale_callbacks_frames_and_finally',async()=>{
 const f=mounted();await f.click('connect');await f.click('enter');f.start();
 for(let cycle=0;cycle<2;cycle++){
  const old=f.delegates.at(-1),session=f.sessions.at(-1),raf=session.frame;
  old.onStreamStopped();await flush();await f.click('reconnect');await f.click('enter');const attempt=f.view.attempt;
  old.onStreamStarted();old.onStreamStopped();session.dispatchEvent(new Event('end'));raf(1,{getViewerPose(){throw Error('stale');}});
  assert.equal(f.view.attempt,attempt);assert.equal(f.view.streaming,false);assert.equal(f.nodes.get('#enter').disabled,true);f.start();f.tick();assert.equal(f.view.connectionState(),'Connected');assert.equal(f.timers.size,1);
 }
 assert.equal(f.count('request'),3);assert.equal(f.count('disconnect'),2);assert.deepEqual(f.commands,['connect','connect','connect']);f.hide();await flush();assert.equal(f.count('disconnect'),3);
});
test('mount_nav_tracks_current_owner_and_control',async()=>{
 const f=mounted();assert.equal(f.nodes.get('#enter').disabled,true);await f.click('connect');assert.equal(f.nodes.get('#enter').disabled,false);
 const gate=deferred();f.gl.makeXRCompatible=()=>gate.promise;const entering=f.click('enter');await flush();assert.equal(f.nodes.get('#enter').disabled,true);assert.equal(f.nodes.get('#connect').disabled,true);
 const leaving=f.click('exit-xr');assert.equal(f.nodes.get('#exit-xr').disabled,true);gate.resolve();await entering;await leaving;assert.equal(f.nodes.get('#enter').disabled,false);
 f.app.client.status.connected=false;f.app.client.onStatus();assert.equal(f.nodes.get('#enter').disabled,true);
 f.hide();await flush();
 const g=mounted();await g.click('connect');await g.click('enter');g.start();const session=g.view.session,media=g.view.media;
 g.app.client.status.connected=false;g.app.client.onStatus();assert.equal(g.nodes.get('#connect').disabled,false);await g.click('connect');
 assert.equal(g.view.session,session);assert.equal(g.view.media,media);assert.equal(g.view.connectionState(),'Connected');assert.equal(g.timers.size,1);assert.equal(g.count('request'),1);assert.deepEqual(g.commands,['connect','connect']);g.hide();await flush();
});
test('pagehide_invalidates_pending_bootstrap_and_entry',async()=>{
 const bootstrap=deferred(),f=mounted({bootstrapObject:()=>bootstrap.promise});const connecting=f.click('connect');f.hide();f.hide();bootstrap.resolve({media:{},development_enabled:false});await connecting;
 assert.equal(f.clients.length,0);assert.equal(f.app,null);assert.equal(f.timers.size,0);assert.equal(f.nodes.get('#enter').disabled,true);
 f.window.dispatchEvent(new Event('pageshow'));assert.equal(f.nodes.get('#reconnect').disabled,false);await f.click('reconnect');assert.equal(f.clients.length,1);assert.equal(f.count('request'),0);
 const gate=deferred(),request=f.navigatorObject.xr.requestSession;f.navigatorObject.xr.requestSession=()=>gate.promise;
 const entering=f.click('enter');await flush();f.hide();const text=f.nodes.get('#status').textContent;gate.resolve(await request());await entering;await flush();
 assert.equal(f.nodes.get('#status').textContent,text);assert.equal(f.count('end'),1);assert.equal(f.count('sdk-create'),0);assert.equal(f.timers.size,0);assert.equal(f.commands.filter(x=>x==='dispose').length,1);
 f.window.dispatchEvent(new Event('pageshow'));f.hide();await flush();assert.equal(f.commands.filter(x=>x==='dispose').length,1);
 // A delayed optional IWER script cannot install a runtime after pagehide.
 const g=mounted({search:'?dev=iwer',bootstrapObject:async()=>({media:{},development_enabled:true})});const scriptPending=g.click('connect');await flush();assert.equal(g.document.head.children.length,1);g.hide();g.document.head.children[0].onload();await scriptPending;assert.equal(g.clients.length,0);assert.equal(g.count('request'),0);
 const h=mounted();await h.click('connect');await h.click('enter');const ending=deferred();h.sessions[0].end=()=>ending.promise;h.hide();h.window.dispatchEvent(new Event('pageshow'));
 assert.equal(h.nodes.get('#reconnect').disabled,true);ending.resolve();await flush();assert.equal(h.nodes.get('#reconnect').disabled,false);assert.equal(h.count('request'),1);h.hide();await flush();
});
test('visibility_change_does_not_end_projection',async()=>{
 const f=fixture();await f.view.enter({});f.start();for(const state of ['hidden','visible-blurred','visible']){f.sessions[0].visibilityState=state;f.sessions[0].dispatchEvent(new Event('visibilitychange'));}
 assert.equal(f.view.connectionState(),'Connected');assert.equal(f.count('end'),0);assert.equal(f.count('disconnect'),0);await f.view.leave();
});
test('projection_loss_preserves_one_control_poller_and_uncertainty',async()=>{
 for(const trigger of ['context','frame','state']){
  const f=mounted();await f.click('connect');await f.click('enter');f.start();const timer=[...f.timers][0];f.app.client.uncertain=true;
  if(trigger==='context')f.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));
  if(trigger==='frame'){f.medias[0].render=()=>{throw Error('frame');};f.tick();}
  if(trigger==='state'){f.medias[0].state='Error';f.tick();}
  await flush();assert.equal(f.app.client.uncertain,true);assert.equal(f.app.client.status.connected,true);assert.equal(f.nodes.get('#status').textContent,COPY.stream_lost);
  assert.equal(f.timers.size,1);assert.equal([...f.timers][0],timer);assert.equal(f.nodes.get('#reconnect').disabled,false);assert.deepEqual(f.commands,['connect']);
  f.canvas.dispatchEvent(new Event('webglcontextrestored'));assert.equal(f.count('sdk-create'),1);f.hide();await flush();
 }
});
