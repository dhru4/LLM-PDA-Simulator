import test from 'node:test';import assert from 'node:assert/strict';import {XRView} from '../media.js';import {Panel,withGlState} from '../panel.js';
// Public WebGL deferred deletion: deleting the current program marks it until unbound;
// isProgram can remain true, while using a marked program raises INVALID_OPERATION.
function publicGl(){
 const state={},enabled=new Set(),programs=new Map(),queries=[],uses=[];let pending=0,reads=0;
 const gl={INVALID_OPERATION:1282,INVALID_VALUE:1281,NO_ERROR:0,makeXRCompatible:async()=>{}};
 for(const name of ['CURRENT_PROGRAM','VERTEX_ARRAY_BINDING','ARRAY_BUFFER_BINDING','FRAMEBUFFER_BINDING','VIEWPORT','ACTIVE_TEXTURE','UNPACK_FLIP_Y_WEBGL','COLOR_WRITEMASK','BLEND_SRC_RGB','BLEND_DST_RGB','BLEND_SRC_ALPHA','BLEND_DST_ALPHA','BLEND_EQUATION_RGB','BLEND_EQUATION_ALPHA','TEXTURE_BINDING_2D','TEXTURE0','TEXTURE_2D','ARRAY_BUFFER','FRAMEBUFFER','DEPTH_TEST','CULL_FACE','SCISSOR_TEST','BLEND','DELETE_STATUS'])gl[name]=name;
 Object.assign(state,{CURRENT_PROGRAM:null,VIEWPORT:[3,4,640,480],COLOR_WRITEMASK:[true,false,true,false],ACTIVE_TEXTURE:gl.TEXTURE0,UNPACK_FLIP_Y_WEBGL:true});
 for(const name of ['VERTEX_ARRAY_BINDING','ARRAY_BUFFER_BINDING','FRAMEBUFFER_BINDING','TEXTURE_BINDING_2D'])state[name]={name};
 for(const [index,name] of ['BLEND_SRC_RGB','BLEND_DST_RGB','BLEND_SRC_ALPHA','BLEND_DST_ALPHA','BLEND_EQUATION_RGB','BLEND_EQUATION_ALPHA'].entries())state[name]=index+1;
 enabled.add(gl.DEPTH_TEST);enabled.add(gl.SCISSOR_TEST);
 gl.getParameter=name=>state[name];gl.isEnabled=name=>enabled.has(name);
 gl.enable=name=>enabled.add(name);gl.disable=name=>enabled.delete(name);
 gl.createProgram=()=>{const p={};programs.set(p,false);return p;};gl.isProgram=p=>programs.has(p);
 gl.deleteProgram=p=>{if(programs.has(p)){if(state.CURRENT_PROGRAM===p)programs.set(p,true);else programs.delete(p);}};
 gl.getProgramParameter=(p,name)=>{queries.push([p,name]);if(!programs.has(p)){pending ||= gl.INVALID_VALUE;return null;}assert.equal(name,gl.DELETE_STATUS);return programs.get(p);};
 gl.useProgram=p=>{uses.push(p);if(p!==null&&(!programs.has(p)||programs.get(p))){pending ||= gl.INVALID_OPERATION;return;}
  const old=state.CURRENT_PROGRAM;state.CURRENT_PROGRAM=p;if(old!==p&&programs.get(old)===true)programs.delete(old);};
 gl.getError=()=>{reads++;const result=pending;pending=0;return result;};
 for(const [method,key] of [['activeTexture','ACTIVE_TEXTURE'],['bindVertexArray','VERTEX_ARRAY_BINDING']])gl[method]=value=>{state[key]=value;};
 for(const [method,key] of [['bindTexture','TEXTURE_BINDING_2D'],['bindBuffer','ARRAY_BUFFER_BINDING'],['bindFramebuffer','FRAMEBUFFER_BINDING']])gl[method]=(_,value)=>{state[key]=value;};
 gl.pixelStorei=(key,value)=>{state[key]=value;};gl.viewport=(...value)=>{state.VIEWPORT=value;};gl.colorMask=(...value)=>{state.COLOR_WRITEMASK=value;};
 gl.blendFuncSeparate=(...values)=>['BLEND_SRC_RGB','BLEND_DST_RGB','BLEND_SRC_ALPHA','BLEND_DST_ALPHA'].forEach((key,i)=>{state[key]=values[i];});
 gl.blendEquationSeparate=(...values)=>['BLEND_EQUATION_RGB','BLEND_EQUATION_ALPHA'].forEach((key,i)=>{state[key]=values[i];});
 return {gl,state,enabled,queries,uses,get pending(){return pending;},get reads(){return reads;},setError(value){pending=value;}};
}

test('gl_state_restore_skips_current_marked_deleted_program_even_when_isProgram_true',()=>{
 const m=publicGl(),p=m.gl.createProgram();m.gl.useProgram(p);m.gl.deleteProgram(p);assert.equal(m.gl.isProgram(p),true);
 m.gl.useProgram(p);assert.equal(m.gl.getError(),m.gl.INVALID_OPERATION); // Establish the model's unsafe public operation.
 const reads=m.reads;withGlState(m.gl,()=>{});assert.equal(m.state.CURRENT_PROGRAM,null);assert.equal(m.pending,0);assert.equal(m.reads,reads);
 assert.deepEqual(m.queries,[[p,m.gl.DELETE_STATUS]]);
});
test('gl_state_restore_preserves_live_program_and_other_state',()=>{
 const m=publicGl(),p=m.gl.createProgram(),other=m.gl.createProgram();m.gl.useProgram(p);
 const saved={...m.state},enabled=[...m.enabled].sort(),result={};
 assert.equal(withGlState(m.gl,()=>{m.gl.useProgram(other);for(const key of Object.keys(m.state))if(key!=='CURRENT_PROGRAM')m.state[key]=null;m.enabled.clear();m.enabled.add(m.gl.BLEND);return result;}),result);
 assert.deepEqual(m.state,saved);assert.deepEqual([...m.enabled].sort(),enabled);assert.equal(m.pending,0);assert.equal(m.reads,0);
 const empty=publicGl();withGlState(empty.gl,()=>empty.gl.useProgram(empty.gl.createProgram()));assert.equal(empty.state.CURRENT_PROGRAM,null);assert.deepEqual(empty.queries,[]);
});
test('gl_state_restore_skips_destroyed_program_without_invalid_delete_status_query',()=>{
 const m=publicGl(),p=m.gl.createProgram();m.gl.useProgram(p);
 withGlState(m.gl,()=>{m.gl.useProgram(null);m.gl.deleteProgram(p);assert.equal(m.gl.isProgram(p),false);});
 assert.equal(m.state.CURRENT_PROGRAM,null);assert.deepEqual(m.queries,[]);assert.equal(m.pending,0);
});
test('gl_state_restore_detects_program_deleted_during_action',()=>{
 const m=publicGl(),p=m.gl.createProgram();m.gl.useProgram(p);
 withGlState(m.gl,()=>m.gl.deleteProgram(p));assert.equal(m.state.CURRENT_PROGRAM,null);assert.equal(m.pending,0);
 assert.deepEqual(m.queries,[[p,m.gl.DELETE_STATUS]]);
});
test('gl_state_restore_keeps_primary_exception_and_never_drains_errors',()=>{
 const m=publicGl(),p=m.gl.createProgram(),error=Error('original action');m.gl.useProgram(p);m.setError(m.gl.INVALID_VALUE);
 assert.throws(()=>withGlState(m.gl,()=>{m.gl.deleteProgram(p);throw error;}),value=>value===error);
 assert.equal(m.pending,m.gl.INVALID_VALUE);assert.equal(m.reads,0);assert.equal(m.state.CURRENT_PROGRAM,null);
});
test('same_canvas_second_entry_after_sdk_program_deletion_has_no_invalid_restore',async()=>{
 const m=publicGl(),first=fixture(),second=fixture();first.canvas.getContext=()=>m.gl;second.view.canvas=first.canvas;
 function configure(f){
  const program=m.gl.createProgram(),panelProgram=m.gl.createProgram(),draw=f.panel.draw.bind(f.panel),dispose=f.panel.dispose.bind(f.panel),disconnect=f.media.disconnect.bind(f.media);
  f.panel.draw=view=>{draw(view);m.gl.useProgram(panelProgram);};f.panel.dispose=()=>{dispose();m.gl.deleteProgram(panelProgram);};
  f.media.render=()=>{f.calls.push('media');m.gl.useProgram(program);};f.media.disconnect=()=>{disconnect();m.gl.deleteProgram(program);};
  const create=f.view.sdk.createSession.bind(f.view.sdk);f.view.sdk.createSession=(...args)=>{if(m.gl.getError()!==m.gl.NO_ERROR)throw Error('Failed to initialize WebGL renderer');return create(...args);};
  return program;
 }
 const firstProgram=configure(first);configure(second);
 await first.view.enter({});first.delegates.onStreamStarted();first.session.callback(1,first.frame);assert.equal(m.state.CURRENT_PROGRAM,firstProgram);
 const late=first.session.callback,stale=first.delegates;await first.view.leave();assert.equal(m.gl.isProgram(firstProgram),true);assert.equal(m.gl.getProgramParameter(firstProgram,m.gl.DELETE_STATUS),true);
 const old=[...first.calls];await second.view.enter({});second.delegates.onStreamStarted();second.session.callback(2,second.frame);
 assert.equal(second.view.streaming,true);assert.equal(m.pending,0);assert.deepEqual(second.calls.slice(-4),['tracking','media','left','right']);
 stale.onStreamStopped();stale.onStreamStarted();late(3,first.frame);assert.deepEqual(first.calls,old);assert.equal(second.view.streaming,true);
 await second.view.leave();for(const f of [first,second]){assert.equal(f.calls.filter(x=>x==='disconnect').length,1);assert.equal(f.calls.filter(x=>x==='delete').length,1);assert.equal(f.calls.filter(x=>x==='end').length,1);assert.equal(f.calls.filter(x=>x==='input-dispose').length,1);assert.equal(f.view.listeners.length,0);assert.equal(f.view.frameId,null);assert.equal(f.view.session,null);assert.equal(f.view.media,null);}
 assert.equal(first.canvas.hidden,true);
});
function fixture(){
 const calls=[],session=new EventTarget(),space=new EventTarget(),canvas=new EventTarget();session.inputSources=[];session.end=async()=>{calls.push('end');session.dispatchEvent(new Event('end'));};session.cancelAnimationFrame=id=>calls.push(['cancel',id]);session.requestAnimationFrame=fn=>(session.callback=fn,1);session.requestReferenceSpace=async()=>space;session.updateRenderState=()=>{};
 const identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],gl={makeXRCompatible:async()=>{},getParameter:name=>name==='VIEWPORT'?[0,0,1,1]:name==='COLOR_WRITEMASK'?[true,true,true,true]:null,isEnabled:()=>false};
 for(const name of ['VIEWPORT','COLOR_WRITEMASK'])gl[name]=name;
 for(const name of ['activeTexture','bindTexture','pixelStorei','useProgram','bindVertexArray','bindBuffer','bindFramebuffer','viewport','colorMask','blendFuncSeparate','blendEquationSeparate','enable','disable'])gl[name]=()=>{};
 canvas.getContext=()=>gl;const panel={anchor(){},setContent(){},draw(view){calls.push(view.eye);},dispose(){calls.push('delete');}};
 const interaction={attach(){calls.push('attach');},frame(){calls.push('input-frame');},dispose(){calls.push('input-dispose');},focus:null};
 const media={state:'Connected',connect(){calls.push('connect');},disconnect(){calls.push('disconnect');},sendTrackingStateToServer(){if(this.state!=='Connected')throw Error('not connected');calls.push('tracking');},render(){calls.push('media');}};
 let options,delegates;const sdk={createSession(o,d){options=o;delegates=d;return media;}};
 const view=new XRView({canvas,interaction,content:()=>({}),sdk,navigatorObject:{xr:{requestSession:async(mode,features)=>{assert.equal(mode,'immersive-vr');assert.deepEqual(features.requiredFeatures,['local','hand-tracking']);return session;}}},Layer:class{getViewport(){return {x:0,y:0,width:1,height:1};}},panelFactory:()=>panel,origin:'https://localhost:8443',onLost:()=>calls.push('lost')});
 const pose={transform:{matrix:identity},views:[{eye:'left'},{eye:'right'}]},frame={session,getViewerPose:()=>pose};
 return {view,session,canvas,calls,frame,gl,media,panel,get options(){return options;},get delegates(){return delegates;}};
}
test('sdk_factory_renderer_failure_is_classified_without_logging_message',async()=>{
 const f=fixture(),records=[],error=Error('Failed to initialize WebGL renderer');error.stack='SECRET-stack';
 f.view.onDiagnostic=record=>{records.push(record);throw Error('SECRET-sink');};f.view.sdk.createSession=()=>{throw error;};
 await assert.rejects(f.view.enter({secret:'SECRET-options'}),value=>value===error);
 assert.deepEqual(records,[{stage:'sdk_create_session',error_name:'Error',session_created:true,sdk_factory_present:true,cleanup_error_name:null},{kind:'sdk_factory',error_code:'RENDERER_INIT'}]);
 assert.equal(f.view.lastFailure,records[0]);assert.ok(records.every(Object.isFrozen));
 assert.ok(!JSON.stringify(records).includes(error.message));assert.ok(!JSON.stringify(records).includes('SECRET'));
 await f.view.leave();assert.equal(records.length,2);
 const outside=fixture(),other=[];outside.view.onDiagnostic=record=>other.push(record);
 outside.media.connect=()=>{throw error;};await assert.rejects(outside.view.enter({}),value=>value===error);
 assert.equal(other.length,1);assert.equal(other[0].stage,'sdk_connect');
});

test('sdk_factory_unrecognized_or_accessor_message_stays_generic',async()=>{
 let reads=0;const inherited=Object.create({message:'Failed to initialize WebGL renderer'});
 const accessor=Object.defineProperty({name:'Error'},'message',{get(){reads++;throw Error('SECRET');}});
 for(const error of [Error('SECRET'),Error('Failed to initialize WebGL renderer\n'),inherited,accessor,null,{message:{secret:'SECRET'}}]){
  const f=fixture(),records=[];f.view.onDiagnostic=record=>records.push(record);f.view.sdk.createSession=()=>{throw error;};
  await assert.rejects(f.view.enter({}),value=>value===error);
  assert.deepEqual(records[1],{kind:'sdk_factory',error_code:'OTHER'});
  assert.ok(!JSON.stringify(records).includes('SECRET'));assert.equal(records.length,2);
 }
 assert.equal(reads,0);
});

test('second_generation_factory_failure_cleans_only_new_owner_and_preserves_original_error',async()=>{
 const first=fixture();await first.view.enter({});first.delegates.onStreamStarted();
 const stale=first.delegates,lateFrame=first.session.callback;await first.view.leave();
 const oldCalls=[...first.calls],second=fixture(),records=[],error=Error('Failed to initialize WebGL renderer');
 second.view.canvas=first.canvas;second.view.onDiagnostic=record=>records.push(record);
 second.view.onEnd=()=>{throw new TypeError('SECRET-cleanup');};
 second.view.sdk.createSession=()=>{stale.onStreamStarted();stale.onStreamStopped(Error('SECRET-old'));lateFrame(2,first.frame);throw error;};
 await assert.rejects(second.view.enter({}),value=>value===error);
 assert.deepEqual(first.calls,oldCalls);assert.equal(first.calls.filter(value=>value==='disconnect').length,1);
 assert.equal(second.calls.filter(value=>value==='end').length,1);assert.equal(second.calls.filter(value=>value==='delete').length,1);
 assert.equal(second.calls.includes('disconnect'),false);assert.equal(second.view.listeners.length,0);
 for(const field of ['session','media','panel','frameId','space','layer','gl'])assert.equal(second.view[field],null);
 assert.equal(second.view.starting,false);assert.equal(second.view.streaming,false);assert.equal(first.canvas.hidden,true);
 assert.equal(records[0].cleanup_error_name,'TypeError');assert.deepEqual(records[1],{kind:'sdk_factory',error_code:'RENDERER_INIT'});
 stale.onStreamStopped();lateFrame(3,first.frame);assert.equal(records.length,2);assert.deepEqual(first.calls,oldCalls);
});

test('public_cloudxr_render_precedes_per_eye_panel_without_color_clear',async()=>{const f=fixture();await f.view.enter({perEyeWidth:1024,perEyeHeight:1024});assert.equal(f.view.streaming,false);f.delegates.onStreamStarted();f.session.callback(100,f.frame);assert.deepEqual(f.calls.slice(-4),['tracking','media','left','right']);assert.equal(f.options.signalingResourcePath,'participant/media');assert.deepEqual(f.options.telemetry,{enabled:false});assert.equal(f.view.streaming,true);await f.view.leave();});
test('xr_permission_hand_and_gl_loss_cleanup_owned_resources',async()=>{const f=fixture();f.view.navigatorObject.xr.requestSession=async()=>{throw Object.assign(Error('private'),{name:'NotAllowedError'});};await assert.rejects(f.view.enter({}),{name:'NotAllowedError'});assert.equal(f.view.session,null);const g=fixture();await g.view.enter({});g.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));await new Promise(resolve=>setImmediate(resolve));assert.ok(g.calls.includes('lost'));assert.ok(g.calls.includes('disconnect'));assert.equal(g.view.session,null);
 const deleted=[];let created=0;const gl={VERTEX_SHADER:1,FRAGMENT_SHADER:2,COMPILE_STATUS:3,createShader(){return ++created;},shaderSource(){},compileShader(){},getShaderParameter(value){return value===1;},deleteShader(value){deleted.push(value);}};
 assert.throws(()=>new Panel(gl,{canvasFactory:()=>({getContext:()=>({})})}));assert.deepEqual(deleted,[2,1]);});
test('repeated_enter_exit_releases_all_listeners_frames_and_gl_objects',async()=>{const f=fixture();for(let i=0;i<3;i++){await f.view.enter({});assert.equal(f.view.listeners.length,1);assert.equal(typeof f.view.attempt.removeEnd,'function');assert.equal(f.canvas.hidden,false);await f.view.leave();assert.equal(f.canvas.hidden,true);assert.equal(f.view.listeners.length,0);assert.equal(f.view.attempt.removeEnd,null);assert.equal(f.view.frameId,null);}assert.equal(f.calls.filter(x=>x==='disconnect').length,3);assert.equal(f.calls.filter(x=>x==='delete').length,3);f.canvas.dispatchEvent(new Event('webglcontextlost'));assert.equal(f.calls.filter(x=>x==='lost').length,0);});
test('media_callbacks_cannot_mutate_or_log_gaze',async()=>{const f=fixture();await f.view.enter({});assert.deepEqual(Object.keys(f.delegates).sort(),['onStreamStarted','onStreamStopped']);assert.ok(!Object.hasOwn(f.options,'availableMessageChannels'));f.delegates.onStreamStopped();await new Promise(resolve=>setImmediate(resolve));assert.equal(f.view.session,null);assert.equal(f.calls.filter(x=>x==='disconnect').length,1);});

test('xr_entry_guard_diagnostics_distinguish_navigator_and_sdk_without_request',async()=>{
 for(const missing of ['navigator','sdk']){
  const f=fixture(),diagnostics=[];let requests=0;f.view.onDiagnostic=record=>diagnostics.push(record);
  f.view.navigatorObject.xr.requestSession=()=>{requests++;throw Error('should not request');};
  if(missing==='navigator')f.view.navigatorObject={};else f.view.sdk={};
  await assert.rejects(f.view.enter({}));assert.equal(requests,0);
  assert.deepEqual(diagnostics,[{stage:missing==='navigator'?'navigator_guard':'sdk_factory_guard',error_name:'Error',session_created:false,sdk_factory_present:missing!=='sdk',cleanup_error_name:null}]);
  assert.equal(f.view.session,null);assert.equal(f.view.listeners.length,0);
 }
});

test('xr_entry_required_features_rejection_preserves_stage_and_exception_name',async()=>{
 for(const name of ['NotSupportedError','SecurityError','NotAllowedError']){
  const f=fixture(),error=Object.assign(Error('private failure'),{name}),requests=[];
  f.view.navigatorObject.xr.requestSession=(...args)=>{requests.push(args);return Promise.reject(error);};
  const pending=f.view.enter({secret:'not logged'});
  assert.deepEqual(requests,[['immersive-vr',{requiredFeatures:['local','hand-tracking']}]],'request remains before first await');
  await assert.rejects(pending,value=>value===error);
  assert.equal(f.view.lastFailure.stage,'request_session');assert.equal(f.view.lastFailure.error_name,name);
  assert.equal(f.view.lastFailure.session_created,false);assert.equal(f.calls.includes('connect'),false);
  assert.equal(f.calls.includes('attach'),false);assert.equal(f.calls.includes('end'),false);
 }
});

test('xr_entry_later_failures_preserve_primary_stage_and_release_owned_resources',async()=>{
 for(const stage of ['webgl_context','make_xr_compatible','reference_space','xr_layer','panel','secure_origin','sdk_create_session','sdk_connect','frame_schedule']){
  const f=fixture(),error=Object.assign(Error('private primary'),{name:'OperationError'}),records=[];
  f.view.onDiagnostic=record=>records.push(record);const fail=()=>{throw error;};
  if(stage==='webgl_context')f.canvas.getContext=fail;
  if(stage==='make_xr_compatible')f.gl.makeXRCompatible=fail;
  if(stage==='reference_space')f.session.requestReferenceSpace=fail;
  if(stage==='xr_layer')f.view.Layer=class{constructor(){fail();}};
  if(stage==='panel')f.view.panelFactory=fail;
  if(stage==='secure_origin')f.view.origin='http://localhost';
  if(stage==='sdk_create_session')f.view.sdk.createSession=fail;
  if(stage==='sdk_connect')f.media.connect=fail;
  if(stage==='frame_schedule')f.session.requestAnimationFrame=fail;
  // Independent cleanup failure must not erase the stage or strand resources.
  f.view.onEnd=()=>{throw new TypeError('private cleanup');};
  await assert.rejects(f.view.enter({}),value=>stage==='secure_origin'?value.message==='unavailable':value===error);
  assert.equal(records.length,stage==='sdk_create_session'?2:1);assert.equal(records[0].stage,stage);
  if(stage==='sdk_create_session')assert.deepEqual(records[1],{kind:'sdk_factory',error_code:'OTHER'});
  assert.equal(records[0].error_name,stage==='secure_origin'?'Error':'OperationError');
  assert.equal(records[0].cleanup_error_name,'TypeError');assert.equal(records[0].session_created,true);
  assert.equal(f.calls.filter(x=>x==='end').length,1);assert.equal(f.view.listeners.length,0);
  for(const key of ['session','media','panel','frameId','space','layer','gl'])assert.equal(f.view[key],null,key);
  assert.equal(f.canvas.hidden,true);assert.equal(f.view.starting,false);
  assert.equal(f.calls.filter(x=>x==='disconnect').length,['sdk_connect','frame_schedule'].includes(stage)?1:0);
  assert.equal(f.calls.filter(x=>x==='delete').length,['secure_origin','sdk_create_session','sdk_connect','frame_schedule'].includes(stage)?1:0);
  f.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));assert.equal(f.calls.includes('lost'),false);
 }
 // Cancelled request/graphics completions do not republish or recreate resources.
 for(const boundary of ['request','compatible','reference']){
  const f=fixture();let resolve;
  const pendingValue=new Promise(done=>{resolve=done;});
  if(boundary==='request')f.view.navigatorObject.xr.requestSession=()=>pendingValue;
  if(boundary==='compatible')f.gl.makeXRCompatible=()=>pendingValue;
  if(boundary==='reference')f.session.requestReferenceSpace=()=>pendingValue;
  const pending=f.view.enter({});await Promise.resolve();await Promise.resolve();
  const retired=f.view.leave(),rejected=assert.rejects(pending);resolve(boundary==='request'?f.session:{});
  await rejected;await retired;assert.equal(f.view.lastFailure,null);assert.equal(f.view.media,null);
  assert.equal(f.calls.filter(x=>x==='end').length,1);assert.equal(f.calls.includes('connect'),false);
 }
});

test('xr_entry_diagnostics_never_expose_exception_message_stack_options_or_credentials',async()=>{
 const f=fixture(),secret='SECRET-cookie-grant-url-path-pose',records=[];
 const error=Object.assign(Error(secret),{name:secret,cause:{secret},stack:secret});
 f.view.onDiagnostic=record=>{records.push(record);throw Error(secret);};
 f.view.navigatorObject.xr.requestSession=()=>Promise.reject(error);
 await assert.rejects(f.view.enter({secret}),value=>value===error);
 assert.equal(records.length,1);assert.equal(records[0].error_name,'OTHER');
 assert.deepEqual(Object.keys(records[0]).sort(),['cleanup_error_name','error_name','sdk_factory_present','session_created','stage']);
 assert.ok(Object.isFrozen(records[0]));assert.ok(JSON.stringify(records).length<256);assert.ok(!JSON.stringify(records).includes(secret));
 await assert.rejects(f.view.enter({secret}),value=>value===error);assert.equal(records.length,2);
 assert.equal(f.view.lastFailure,records[1]);assert.equal(f.view.starting,false);
 const g=fixture(),frameRecords=[];await g.view.enter({});
 g.view.onDiagnostic=record=>{frameRecords.push(record);throw error;};
 const late=g.session.callback;g.frame.getViewerPose=()=>{throw error;};
 g.media.disconnect=()=>{g.calls.push('disconnect');throw new TypeError(secret);};
 late(1,g.frame);late(2,g.frame);await new Promise(resolve=>setImmediate(resolve));
 assert.equal(frameRecords.length,3);const legacy=frameRecords.filter(record=>Object.hasOwn(record,'stage'));
 assert.equal(legacy.length,1);assert.equal(legacy[0].stage,'frame');
 assert.equal(legacy[0].cleanup_error_name,'TypeError');assert.equal(legacy[0].error_name,'OTHER');
 assert.deepEqual(frameRecords.filter(record=>record.event).map(record=>[record.event,record.cleanup]),[['view_loss','pending'],['loss_cleanup','failed']]);
 assert.ok(!JSON.stringify(frameRecords).includes(secret));
 assert.equal(g.calls.filter(x=>x==='end').length,1);assert.equal(g.calls.filter(x=>x==='delete').length,1);
 assert.equal(g.view.session,null);assert.equal(g.view.media,null);assert.equal(g.view.listeners.length,0);
});

test('cloudxr_tracking_waits_for_connected_stream_receipt',async()=>{
 const f=fixture();f.media.state='Connecting';await f.view.enter({});
 for(let i=0;i<3;i++)f.session.callback(i,f.frame);
 assert.equal(f.calls.filter(x=>x==='input-frame').length,3);assert.equal(f.calls.filter(x=>x==='left').length,3);
 assert.equal(f.calls.includes('tracking'),false);assert.equal(f.calls.includes('media'),false);assert.equal(f.calls.includes('lost'),false);
 f.delegates.onStreamStarted();f.session.callback(4,f.frame);assert.equal(f.calls.includes('tracking'),false);
 f.view.streaming=false;f.media.state='Connected';f.session.callback(5,f.frame);assert.equal(f.calls.includes('tracking'),false);
 f.delegates.onStreamStarted();f.session.callback(6,f.frame);assert.deepEqual(f.calls.slice(-4),['tracking','media','left','right']);
 const old=f.delegates,late=f.session.callback;old.onStreamStopped();await new Promise(resolve=>setImmediate(resolve));
 await f.view.leave();late(7,f.frame);assert.equal(f.calls.filter(x=>x==='disconnect').length,1);
 assert.equal(f.calls.filter(x=>Array.isArray(x)&&x[0]==='cancel').length,1);
 await f.view.enter({});old.onStreamStarted();assert.equal(f.view.streaming,false);
 await f.view.leave();assert.equal(f.calls.filter(x=>x==='end').length,2);
});

test('media_loss_diagnostics_distinguish_sdk_webgl_and_frame_before_cleanup',async()=>{
 for(const trigger of ['sdk_stream_stopped','webgl_context_lost','frame']){
  const f=fixture(),records=[];let finish;
  f.view.onDiagnostic=record=>{records.push(record);if(record.event==='view_loss')assert.equal(f.calls.includes('disconnect'),false);};
  f.session.end=()=>{f.calls.push('end');return new Promise(resolve=>{finish=resolve;});};
  await f.view.enter({});f.delegates.onStreamStarted();f.media.state=trigger==='frame'?'Connected':'Disconnected';
  const error=Object.assign(new TypeError('SECRET'),{code:0,reasonCode:4294967295});
  if(trigger==='sdk_stream_stopped')f.delegates.onStreamStopped(error);
  if(trigger==='webgl_context_lost')f.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));
  if(trigger==='frame'){f.frame.getViewerPose=()=>{throw error;};f.session.callback(1,f.frame);}
  assert.equal(records.length,2,'pending end must not delay first loss');
  assert.deepEqual(records[1],{event:'view_loss',trigger,error_present:trigger!=='webgl_context_lost',
   error_name:trigger==='webgl_context_lost'?null:'TypeError',code:trigger==='webgl_context_lost'?null:0,
   reason_code:trigger==='webgl_context_lost'?null:4294967295,sdk_state:trigger==='frame'?'Connected':'Disconnected',stream_started:true,
   session_created:true,cleanup:'pending',cleanup_error_name:null});
  assert.equal(f.view.session,null);assert.equal(f.view.listeners.length,0);assert.equal(f.calls.filter(x=>x==='end').length,1);
  finish();await new Promise(resolve=>setImmediate(resolve));
  assert.equal(records[2].event,'loss_cleanup');assert.equal(records[2].cleanup,'complete');assert.equal(records[2].cleanup_error_name,null);
  assert.deepEqual(records[2],{...records[1],event:'loss_cleanup',cleanup:'complete'});
  assert.equal(records.length,trigger==='frame'?4:3);
 }
 const f=fixture(),records=[];f.view.onDiagnostic=r=>records.push(r);await f.view.enter({});
 f.session.end=async()=>{throw new TypeError('SECRET-cleanup');};f.delegates.onStreamStopped();
 await new Promise(resolve=>setImmediate(resolve));
 assert.equal(records[1].cleanup,'failed');assert.equal(records[1].cleanup_error_name,'TypeError');
 assert.equal(records[0].error_present,false);assert.equal(records[0].error_name,null);
});

test('media_loss_numeric_codes_redact_payloads_and_throwing_getters',async()=>{
 const keys=['event','trigger','error_present','error_name','code','reason_code','sdk_state','stream_started','session_created','cleanup','cleanup_error_name'].sort();
 for(const value of [0,-2147483648,4294967295,-2147483649,4294967296,NaN,Infinity,1.5,'0',{},Symbol('SECRET')]){
  const f=fixture(),records=[],error=Object.assign(new Error('SECRET'),{code:value,reasonCode:value,stack:'SECRET',cause:{secret:'SECRET'}});
  f.view.onDiagnostic=record=>{records.push(record);throw new Error('SECRET-sink');};await f.view.enter({secret:'SECRET'});
  f.delegates.onStreamStopped(error);await new Promise(resolve=>setImmediate(resolve));
  const expected=Number.isSafeInteger(value)&&value>=-2147483648&&value<=4294967295?value:null;
  assert.equal(records.length,2);assert.equal(records[0].code,expected);assert.equal(records[0].reason_code,expected);
  for(const record of records){assert.deepEqual(Object.keys(record).sort(),keys);assert.ok(Object.isFrozen(record));
   assert.ok(Buffer.byteLength('XRView failure '+JSON.stringify(record))<=512);assert.ok(!JSON.stringify(record).includes('SECRET'));}
  assert.equal(records[1].cleanup,'complete');assert.equal(f.calls.filter(x=>x==='disconnect').length,1);
 }
 for(const error of [undefined,null,42,'SECRET',Symbol('SECRET'),Object.defineProperties({},
  Object.fromEntries(['name','code','reasonCode'].map(key=>[key,{get(){throw Error('SECRET');}}])))]){
  const f=fixture(),records=[];f.view.onDiagnostic=record=>records.push(record);await f.view.enter({});
  Object.defineProperty(f.media,'state',{get(){throw Error('SECRET');}});f.delegates.onStreamStopped(error);
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(records[0].sdk_state,'UNKNOWN');assert.equal(records[0].code,null);assert.equal(records[0].reason_code,null);
  assert.equal(records[0].error_present,error!==undefined&&error!==null);
  assert.equal(records[0].error_name,error===undefined||error===null?null:'OTHER');assert.ok(!JSON.stringify(records).includes('SECRET'));
 }
});

test('media_loss_diagnostics_deduplicate_reentrant_stale_and_manual_cleanup',async()=>{
 const f=fixture(),records=[];let finish;f.view.onDiagnostic=r=>records.push(r);
 await f.view.enter({});const old=f.delegates,late=f.session.callback;
 f.session.end=()=>{f.calls.push('end');return new Promise(resolve=>{finish=resolve;});};
 f.view.onLost=()=>{f.calls.push('lost');old.onStreamStopped(new Error('later'));f.canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));};
 f.media.disconnect=()=>{f.calls.push('disconnect');old.onStreamStopped();};
 const error=Object.defineProperty(new Error('SECRET'),'code',{get(){old.onStreamStopped();return 0;}});
 old.onStreamStopped(error);old.onStreamStopped();late(1,f.frame);
 assert.equal(records.length,1);assert.equal(records[0].trigger,'sdk_stream_stopped');assert.equal(records[0].code,0);
 assert.equal(f.calls.filter(x=>x==='lost').length,1);assert.equal(f.calls.filter(x=>x==='disconnect').length,1);assert.equal(f.calls.filter(x=>x==='end').length,1);
 await assert.rejects(f.view.enter({}));finish();await f.view.leave();
 assert.equal(records.filter(r=>r.event==='loss_cleanup').length,1,'retirement must complete before replacement');
 f.session.end=async()=>{f.calls.push('end');};await f.view.enter({});const before=records.length;
 old.onStreamStarted();old.onStreamStopped();late(2,f.frame);await new Promise(resolve=>setImmediate(resolve));
 assert.equal(records.length,before,'superseded callbacks cannot publish into a newer attempt');assert.equal(f.view.streaming,false);
 f.delegates.onStreamStarted();assert.equal(records.length,before+1);assert.equal(records.at(-1).event,'stream_started');
 await f.view.leave();await f.view.leave();assert.equal(records.length,before+1,'manual cleanup is not a loss');
 assert.equal(f.calls.filter(x=>x==='end').length,2);assert.equal(f.calls.filter(x=>x==='disconnect').length,2);assert.equal(f.view.listeners.length,0);
 const g=fixture(),ordinary=[];g.view.onDiagnostic=r=>ordinary.push(r);await g.view.enter({});
 g.session.dispatchEvent(new Event('end'));await g.view.leave();assert.deepEqual(ordinary.map(r=>[r.event,r.trigger]),[['view_loss','session_ended'],['loss_cleanup','session_ended']]);assert.equal(g.view.session,null);
});

test('media_stream_start_receipt_is_once_per_generation_and_not_media_success',async()=>{
 const f=fixture(),records=[];f.view.onDiagnostic=r=>records.push(r);f.media.state='Connecting';await f.view.enter({});
 f.delegates.onStreamStarted();f.delegates.onStreamStarted();f.session.callback(1,f.frame);
 assert.equal(records.length,1);assert.deepEqual(records[0],{event:'stream_started',trigger:null,error_present:false,error_name:null,
  code:null,reason_code:null,sdk_state:'Connecting',stream_started:true,session_created:true,cleanup:'not_applicable',cleanup_error_name:null});
 assert.equal(f.calls.includes('tracking'),false);assert.equal(f.calls.includes('media'),false);assert.ok(f.calls.includes('left'));
 f.media.state='Connected';f.session.callback(2,f.frame);assert.ok(f.calls.includes('tracking'));
 const old=f.delegates;old.onStreamStopped();await new Promise(resolve=>setImmediate(resolve));
 assert.equal(records.length,3);assert.equal(records[1].stream_started,true);
 await f.view.enter({});old.onStreamStarted();assert.equal(records.length,3);assert.equal(f.view.streaming,false);
 f.delegates.onStreamStopped();await new Promise(resolve=>setImmediate(resolve));
 assert.equal(records.length,5);assert.equal(records[3].stream_started,false);
});
