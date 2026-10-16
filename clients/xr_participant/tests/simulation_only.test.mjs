import test from 'node:test';
import assert from 'node:assert/strict';
import {ParticipantApp} from '../app.js';
import {XRView} from '../media.js';
import {Panel,withGlState} from '../panel.js';
import {Interaction} from '../interaction.js';
import {COPY} from '../copy.js';
const identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];
function fixture(){
 const calls=[],sessions=[],delegates=[],medias=[],panels=[],listeners=[];
 const canvas=new EventTarget(),gl={makeXRCompatible:async()=>{},getParameter:name=>name==='VIEWPORT'?[0,0,1,1]:name==='COLOR_WRITEMASK'?[true,true,true,true]:null,isEnabled:()=>false};
 for(const name of ['VIEWPORT','COLOR_WRITEMASK'])gl[name]=name;
 for(const name of ['activeTexture','bindTexture','pixelStorei','useProgram','bindVertexArray','bindBuffer','bindFramebuffer','viewport','colorMask','blendFuncSeparate','blendEquationSeparate','enable','disable'])gl[name]=()=>{};
 canvas.getContext=()=>gl;
 const input=new Interaction({activate:id=>app.activate(id)});
 const client={status:{connected:true},hostRevision:1,sessionId:'s',uncertain:false,
  async connect(){calls.push('control-connect');},async refresh(){calls.push('control-status');client.onStatus();},async catalog(){return {entries:[{id:'demo',label:'Demo'}],next_cursor:null};},async mutate(...args){calls.push(['mutate',...args]);return {accepted:true,audit:'durable'};},dispose(){calls.push('control-dispose');}};
 const view=new XRView({canvas,interaction:input,content:()=>app.xrContent(),origin:'https://localhost',
  navigatorObject:{xr:{async requestSession(){const s=new EventTarget();s.inputSources=[];s.visibilityState='visible';s.requestReferenceSpace=async()=>new EventTarget();s.updateRenderState=()=>{};
   const add=s.addEventListener.bind(s);s.addEventListener=(type,fn)=>{listeners.push({s,type,fn});add(type,fn);};
   s.requestAnimationFrame=fn=>(s.callback=fn,1);s.cancelAnimationFrame=()=>calls.push('raf-cancel');s.end=async()=>{calls.push('end');s.dispatchEvent(new Event('end'));};sessions.push(s);return s;}}},
  Layer:class{getViewport(){return {x:0,y:0,width:1,height:1};}},
  panelFactory:()=>{const p={anchor(){},hit(){return null;},setContent(value){p.content=value;},draw(v){calls.push(v.eye);},dispose(){calls.push('panel-dispose');}};panels.push(p);return p;},
  sdk:{createSession(options,d){delegates.push(d);const m={state:'Connecting',connect(){calls.push('media-connect');},disconnect(){calls.push('media-disconnect');},sendTrackingStateToServer(){calls.push('tracking');},render(){calls.push('media');}};medias.push(m);return m;}},
  onEnd:()=>calls.push('onEnd')});
 const timers=new Set(),app=new ParticipantApp({client,interaction:input,view,setTimer:fn=>(timers.add(fn),fn),clearTimer:fn=>timers.delete(fn)});
 const pose={transform:{matrix:identity},views:[{eye:'left'},{eye:'right'}]};
 const tick=()=>{const s=sessions.at(-1);s.callback(1,{session:s,getViewerPose:()=>pose});};
 const start=()=>{medias.at(-1).state='Connected';delegates.at(-1).onStreamStarted();};
 return {app,view,input,client,calls,canvas,sessions,delegates,medias,panels,listeners,timers,tick,start};
}
test('xr_content_has_one_approved_label_and_no_menu',async()=>{
 const f=fixture();await f.view.enter({});f.start();
 for(const state of ['ready','preparing','running','completed'])for(const feedback of Object.values(COPY)){
  f.client.status={[state]:true,connected:false};f.app.feedback=feedback;f.app.modal='start';f.app.entries=[{id:'demo',label:'Demo'}];f.input.armed={target:'confirm'};
  assert.deepEqual(f.app.xrContent(),{title:'Connected',buttons:[],footer:[],statusOnly:true});assert.equal(f.app.modal,null);assert.equal(f.input.armed,null);
 }await f.app.dispose();
});
test('xr_status_control_loss_does_not_hide_live_media',async()=>{
 const f=fixture();await f.app.connect();await f.view.enter({});f.start();
 f.client.status.connected=false;f.client.onStatus();assert.equal(f.app.feedback,COPY.disconnected);assert.equal(f.timers.size,0);
 for(const status of [{connected:false},{connected:true,ready:true},{connected:false,reason:'expired'},{connected:true,running:true}]){
  f.client.status=status;f.client.hostRevision++;f.client.onStatus();f.tick();assert.equal(f.panels.at(-1).content.title,'Connected');
 }assert.equal(f.calls.filter(x=>Array.isArray(x)).length,0);await f.app.dispose();
});
test('control_recovery_clears_only_stale_disconnected_feedback',async()=>{
 const f=fixture();await f.app.connect();f.client.status.connected=false;f.client.onStatus();assert.equal(f.app.feedback,COPY.disconnected);
 f.client.status.connected=true;f.client.onStatus();assert.equal(f.app.feedback,'');assert.equal(f.timers.size,0);
 f.client.uncertain=true;for(const feedback of [COPY.unknown_result,COPY.audit_failed,COPY.stream_lost,COPY.selection_rejected]){f.app.feedback=feedback;f.client.onStatus();assert.equal(f.app.feedback,feedback);assert.equal(f.client.uncertain,true);}
 assert.equal(f.calls.filter(x=>x==='control-connect').length,1);await f.app.dispose();
});
test('xr_status_requires_current_stream_and_sdk_state',async()=>{
 for(const started of [false,true]){for(const state of ['Initialized','Connecting','Connected','Disconnecting','Disconnected','Error','other',null]){
  const f=fixture();assert.equal(f.view.connectionState(),'Disconnected');const pending=f.view.enter({});assert.equal(f.view.connectionState(),'Reconnecting');await pending;if(started)f.start();
  f.medias[0].state=state;const expected=state==='Connecting'||state==='Initialized'&&!started?'Reconnecting':state==='Connected'&&started?'Connected':'Disconnected';
  assert.equal(f.view.connectionState(),expected,`${started}/${state}`);f.tick();
  if(['Disconnecting','Disconnected','Error'].includes(state)){assert.equal(f.app.xrContent().title,expected);assert.equal(f.view.session,null);assert.equal(f.calls.filter(x=>x==='media-disconnect').length,1);}
  else assert.equal(f.panels[0].content.title,expected);
  await f.view.leave();assert.equal(f.view.connectionState(),'Disconnected');
 }}
});
test('xr_status_disconnect_reentry_ignores_stale_callbacks',async()=>{
 const f=fixture();await f.view.enter({});f.start();const old=f.delegates[0],frame=f.sessions[0].callback,end=f.listeners.find(x=>x.s===f.sessions[0]&&x.type==='end').fn;
 let duringLoss;f.view.onLost=()=>{duringLoss=f.view.connectionState();};old.onStreamStopped();await f.view.leave();assert.equal(duringLoss,'Disconnected');
 await f.view.enter({});assert.equal(f.view.connectionState(),'Reconnecting');f.start();const before=f.calls.slice();old.onStreamStarted();old.onStreamStopped();end();frame(9,{});
 assert.equal(f.view.connectionState(),'Connected');assert.deepEqual(f.calls,before);await f.view.leave();
});
test('xr_active_input_cannot_mutate_or_confirm',async()=>{
 const f=fixture();await f.app.connect();assert.equal(f.app.content().title,COPY.choose);assert.equal(f.calls.filter(Array.isArray).length,0);
 for(const starting of [true,false]){f.view.starting=starting;f.view.session=starting?null:{};
  for(const id of ['select:demo','prepare','start','reset','exit','confirm','cancel','next','previous']){f.app.modal='start';f.input.armed={target:id};await f.app.activate(id);await f.app.perform(id);assert.equal(f.app.modal,null);assert.equal(f.input.armed,null);}
 }assert.equal(f.calls.filter(Array.isArray).length,0);
 f.view.session=null;f.view.starting=false;f.app.modal='start';f.app.modalRevision=1;
 let settle;f.client.refresh=()=>new Promise(resolve=>settle=resolve);const confirmation=f.app.activate('confirm');f.view.starting=true;settle();await confirmation;
 assert.equal(f.calls.filter(Array.isArray).length,0);f.view.starting=false;await f.app.dispose();
});
test('xr_entry_does_not_select_prepare_or_start',async()=>{
 const f=fixture();await f.app.connect();f.app.modal='start';f.input.armed={target:'confirm'};await f.view.enter({});f.start();for(let i=0;i<6;i++)f.tick();
 assert.equal(f.calls.filter(Array.isArray).length,0);assert.equal(f.calls.filter(x=>x==='tracking').length,6);assert.equal(f.calls.filter(x=>x==='media').length,6);
 assert.equal(f.calls.filter(x=>x==='left').length,6);assert.equal(f.calls.filter(x=>x==='right').length,6);assert.equal(f.app.modal,null);assert.equal(f.input.armed,null);await f.app.dispose();
});
test('xr_status_badge_has_no_hit_targets',()=>{
 const text=[],rects=[],p=Object.create(Panel.prototype);Object.assign(p,{model:null,width:1,height:.75,buttons:[{id:'old'}],canvas:{},context:{clearRect(){},fillRect(...args){rects.push(args);},fillText(...args){text.push(args);}},gl:{activeTexture(){},bindTexture(){},pixelStorei(){},texImage2D(){}}});
 p.anchor({transform:{matrix:identity}});
 for(const title of ['Connected','Reconnecting','Disconnected']){text.length=rects.length=0;p.setContent({title,statusOnly:true,buttons:[{id:'start',label:'START'}],footer:['unwanted']},'start');
  assert.deepEqual(text,[[title,382,732]]);assert.deepEqual(rects,[[364,700,296,48]]);assert.ok(rects[0][2]*rects[0][3]<1024*768*.03);assert.deepEqual(p.buttons,[]);assert.equal(p.focus,null);assert.equal(p.hit({transform:{matrix:identity}}),null);
 }
 // Exercise real Panel.draw for both eyes inside its production state guard.
 const f=fixture(),gl=f.canvas.getContext();let viewport=[7,8,9,10],draws=0;
 gl.getParameter=name=>name==='VIEWPORT'?viewport:name==='COLOR_WRITEMASK'?[true,false,true,false]:null;
 gl.viewport=(...v)=>{viewport=v;};gl.blendFunc=()=>{};gl.getUniformLocation=()=>0;gl.uniform1i=()=>{};gl.uniformMatrix4fv=()=>{};gl.drawArrays=()=>draws++;
 p.gl=gl;withGlState(gl,()=>{for(const eye of ['left','right'])p.draw({eye,projectionMatrix:identity,transform:{inverse:{matrix:identity}}},{x:0,y:0,width:100,height:100},{});});
 assert.equal(draws,2);assert.deepEqual(viewport,[7,8,9,10]);
});
test('xr_loss_cleanup_and_reentry_are_owned',async()=>{
 for(const trigger of ['stop','context','frame','end','pagehide']){
  const f=fixture();await f.app.connect();await f.view.enter({});f.start();
  if(trigger==='stop')f.delegates[0].onStreamStopped();
  if(trigger==='context')f.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));
  if(trigger==='frame'){f.medias[0].render=()=>{throw Error('frame');};f.tick();}
  if(trigger==='end')f.sessions[0].dispatchEvent(new Event('end'));
  if(trigger==='pagehide')await f.app.dispose();
  await Promise.resolve();await f.view.leave();await f.view.leave();assert.equal(f.view.connectionState(),'Disconnected');assert.equal(f.view.listeners.length,0);assert.equal(f.input.listeners.length,0);
  for(const label of ['raf-cancel','media-disconnect','panel-dispose','onEnd'])assert.equal(f.calls.filter(x=>x===label).length,1,`${trigger}/${label}`);
  if(trigger!=='pagehide'){await f.view.enter({});f.start();f.tick();assert.equal(f.view.connectionState(),'Connected');await f.app.dispose();}
  assert.equal(f.timers.size,0);
 }
});

test('xr_cancel_pending_entry_cannot_dispose_replacement',async()=>{
 const f=fixture(),request=f.view.navigatorObject.xr.requestSession;let resolve;
 f.view.navigatorObject.xr.requestSession=()=>new Promise(done=>resolve=done);
 const old=f.view.enter({}),rejected=assert.rejects(old,/unavailable/),retirement=f.view.leave();assert.equal(f.view.connectionState(),'Disconnected');
 await assert.rejects(f.view.enter({}),/unavailable/);
 const retired=await request();resolve(retired);await rejected;await retirement;
 f.view.navigatorObject.xr.requestSession=request;await f.view.enter({});f.start();const current=f.view.session;
 retired.dispatchEvent(new Event('end'));assert.equal(f.view.session,current);assert.equal(f.view.connectionState(),'Connected');
 assert.equal(f.calls.filter(x=>x==='end').length,1);assert.equal(f.calls.filter(x=>x==='media-disconnect').length,0);
 await f.app.dispose();assert.equal(f.calls.filter(x=>x==='media-disconnect').length,1);
});
import {InterfaceClient} from '../client.js';
test('mounted_connect_enter_xr_uses_status_only_production_composition',async()=>{
 const keys=['document','window','navigator','location','CloudXR','XRWebGLLayer','fetch','setInterval','clearInterval'];
 const originals=new Map(keys.map(key=>[key,Object.getOwnPropertyDescriptor(globalThis,key)]));
 const methods=Object.fromEntries(['connect','catalog','refresh','mutate','dispose'].map(key=>[key,InterfaceClient.prototype[key]]));
 const f=fixture(),nodes=new Map(),events=new Map(),labels=[],mutations=[],timers=new Set(),gl=f.canvas.getContext();
 const node=()=>({textContent:'',disabled:false,hidden:true,children:[],addEventListener(type,fn){this[type]=fn;},replaceChildren(...items){this.children=items;},append(item){this.children.push(item);},setAttribute(){}});
 for(const selector of ['#participant','#controls','#status','#connect','#enter','#exit-xr','#reconnect','#sources','#catalog'])nodes.set(selector,node());nodes.set('canvas',f.canvas);
 for(const method of ['createShader','createProgram','createBuffer','createTexture','createVertexArray'])gl[method]=()=>({});
 for(const method of ['shaderSource','compileShader','attachShader','linkProgram','bufferData','enableVertexAttribArray','vertexAttribPointer','texParameteri','texImage2D','blendFunc','uniform1i','uniformMatrix4fv','drawArrays','deleteTexture','deleteBuffer','deleteVertexArray','deleteProgram','deleteShader'])gl[method]=()=>{};
 gl.getShaderParameter=gl.getProgramParameter=()=>true;gl.getAttribLocation=()=>0;gl.getUniformLocation=()=>0;
 const set=(key,value)=>Object.defineProperty(globalThis,key,{configurable:true,writable:true,value});
 try{
  set('document',{querySelector:selector=>nodes.get(selector),createElement:type=>type==='canvas'?{getContext:()=>({clearRect(){},fillRect(){},fillText(text){labels.push(text);}})}:node()});
  set('window',{addEventListener:(type,fn)=>events.set(type,fn)});set('location',{origin:'https://localhost',search:''});
  set('navigator',f.view.navigatorObject);set('CloudXR',f.view.sdk);set('XRWebGLLayer',f.view.Layer);
  set('fetch',async()=>new Response(JSON.stringify({clientId:'xr-client',endpoint:'wss://localhost/xr-control',grant:'A'.repeat(43),media:{},development_enabled:false})));
  set('setInterval',fn=>(timers.add(fn),fn));set('clearInterval',fn=>timers.delete(fn));
  InterfaceClient.prototype.connect=async function(){this.sessionId='s';this.status={connected:true};};
  InterfaceClient.prototype.catalog=async()=>({entries:[{id:'demo',label:'Demo'}],next_cursor:null});
  InterfaceClient.prototype.refresh=async function(){this.onStatus?.();};
  InterfaceClient.prototype.mutate=async(...args)=>{mutations.push(args);return {accepted:true,audit:'durable'};};
  InterfaceClient.prototype.dispose=()=>{};
  await import('../app.js?task36-mounted-composition');await nodes.get('#connect').click();assert.equal(nodes.get('#status').textContent,COPY.choose);
  await nodes.get('#enter').click();assert.equal(f.sessions.length,1);f.start();
  const session=f.sessions[0],pose={transform:{matrix:identity},views:['left','right'].map(eye=>({eye,projectionMatrix:identity,transform:{inverse:{matrix:identity}}}))};
  for(let i=0;i<3;i++)session.callback(i,{session,getViewerPose:()=>pose});
  assert.deepEqual(labels,['Connected','Connected','Connected']);assert.deepEqual(mutations,[]);
  for(const button of nodes.get('#controls').children)if(button.click)await button.click();assert.deepEqual(mutations,[]);
  events.get('pagehide')();await Promise.resolve();assert.equal(timers.size,0);assert.equal(f.calls.filter(x=>x==='media-disconnect').length,1);
 }finally{Object.assign(InterfaceClient.prototype,methods);for(const [key,value] of originals){if(value)Object.defineProperty(globalThis,key,value);else delete globalThis[key];}}
});
test('queued_confirmation_is_revoked_even_after_xr_entry_and_end',async()=>{
 const f=fixture();f.app.modal='start';f.app.modalRevision=1;let settle;
 f.client.refresh=()=>new Promise(resolve=>settle=resolve);const pending=f.app.activate('confirm');
 await f.view.enter({});f.start();await f.view.leave();settle();await pending;
 assert.equal(f.calls.filter(Array.isArray).length,0);assert.equal(f.app.modal,null);await f.app.dispose();
});
