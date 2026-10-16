import {Panel,withGlState} from './panel.js';
import {finitePose} from './interaction.js';

const ERROR_NAMES=new Set(['NotSupportedError','SecurityError','NotAllowedError','InvalidStateError','OperationError','TypeError','Error']);
const FAILURE_STAGES=new Set(['ownership_guard','navigator_guard','sdk_factory_guard','request_session','webgl_context',
  'make_xr_compatible','reference_space','xr_layer','panel','secure_origin','sdk_create_session','sdk_connect','frame_schedule','frame']);
function errorName(error){try{const name=error?.name;return ERROR_NAMES.has(name)?name:'OTHER';}catch{return 'OTHER';}}
const SDK_STATES=new Set(['Initialized','Connecting','Connected','Disconnecting','Disconnected','Error']);
function publicCode(error,key){
  try{const value=error?.[key];return Number.isSafeInteger(value)&&value>=-2147483648&&value<=4294967295?value:null;}catch{return null;}
}
function sdkState(media){try{const state=media?.state;return SDK_STATES.has(state)?state:'UNKNOWN';}catch{return 'UNKNOWN';}}
function sdkFactoryCode(error){
  try{
    const descriptor=Object.getOwnPropertyDescriptor(error,'message');
    if(descriptor&&Object.hasOwn(descriptor,'value')&&descriptor.value==='Failed to initialize WebGL renderer')return 'RENDERER_INIT';
  }catch{}
  return 'OTHER';
}

// Media only: this owner has no command transport, study logger, or message channel.
export class XRView {
  constructor({canvas,interaction,content,onLost=()=>{},onEnd=()=>{},onState=()=>{},onFrame=()=>{},onDiagnostic=()=>{},sdk=globalThis.CloudXR,
    navigatorObject=globalThis.navigator,Layer=globalThis.XRWebGLLayer,panelFactory=gl=>new Panel(gl),origin=globalThis.location?.origin}) {
    Object.assign(this,{canvas,interaction,content,onLost,onEnd,onState,onFrame,onDiagnostic,sdk,navigatorObject,Layer,panelFactory,origin});
    this.session=null;this.media=null;this.panel=null;this.frameId=null;this.generation=0;this.listeners=[];this.starting=false;this.streaming=false;
    this.lastFailure=null;this.attempt=null;this.retiring=false;this.state='ended';
  }
  notifyState(state,attempt=this.attempt){
    if(this.attempt!==attempt)return;
    this.state=state;try{this.onState(state);}catch{}
  }
  connectionState(){
    const attempt=this.attempt;
    if(!attempt||attempt.generation!==this.generation||attempt.lossReported||attempt.cleaned||(!this.session&&!this.starting))return 'Disconnected';
    if(!this.media)return this.starting?'Reconnecting':'Disconnected';
    const state=sdkState(this.media);
    if(state==='Connected')return this.session&&this.streaming&&attempt.streamReported?'Connected':'Disconnected';
    if(state==='Connecting'||(state==='Initialized'&&!attempt.streamReported))return 'Reconnecting';
    return 'Disconnected';
  }
  recordFailure(stage,error,attempt,cleanupError=null){
    if(!attempt||this.attempt!==attempt||!FAILURE_STAGES.has(stage))return;
    const kind=stage==='frame'?'frameReported':'entryReported';
    if(attempt[kind])return;attempt[kind]=true;
    const record=Object.freeze({stage,error_name:errorName(error),session_created:attempt.sessionCreated,
      sdk_factory_present:attempt.factoryPresent,cleanup_error_name:cleanupError===null?null:errorName(cleanupError)});
    this.lastFailure=record;
    try{this.onDiagnostic(record);}catch{} // Optional local evidence must not change ownership or the primary error.
  }
  recordEvent(record,attempt){
    if(this.attempt!==attempt)return;
    try{
      const safe=Object.freeze(record);
      if(new TextEncoder().encode('XRView failure '+JSON.stringify(safe)).byteLength<=512)this.onDiagnostic(safe);
    }catch{} // Only fixed scalar records reach this optional sink.
  }
  async enter(options){
    if(this.session||this.starting||this.retiring){const error=new Error('unavailable');this.recordFailure('ownership_guard',error,this.attempt);throw error;}
    this.starting=true;const generation=++this.generation;
    const attempt={generation,sessionCreated:false,factoryPresent:false,entryReported:false,frameReported:false,
      streamReported:false,lossReported:false,loss:null};
    attempt.entryDone=new Promise(resolve=>{attempt.finishEntry=resolve;});
    this.attempt=attempt;this.lastFailure=null;this.notifyState('entering',attempt);let stage='navigator_guard';
    try{
      // Factory presence is a boolean only; no SDK object/options enter diagnostics.
      const hasNavigator=!!this.navigatorObject?.xr;stage='sdk_factory_guard';
      attempt.factoryPresent=typeof this.sdk?.createSession==='function';
      stage='navigator_guard';if(!hasNavigator)throw new Error('unavailable');
      stage='sdk_factory_guard';if(!attempt.factoryPresent)throw new Error('unavailable');
      stage='request_session';
      const session=await this.navigatorObject.xr.requestSession('immersive-vr',{requiredFeatures:['local','hand-tracking']});
      attempt.sessionCreated=true;attempt.session=session;
      attempt.endProof=new Promise(resolve=>{attempt.confirmEnd=resolve;});
      const ended=()=>{
        if(this.attempt!==attempt)return;
        attempt.ended=true;attempt.confirmEnd();
        if(generation===this.generation&&this.session===session)this.lost('session_ended');
      };
      session.addEventListener('end',ended);attempt.removeEnd=()=>session.removeEventListener('end',ended);
      if(generation!==this.generation)throw new Error('unavailable');
      this.session=session;this.canvas.hidden=false;
      const listen=(object,type,fn)=>{object.addEventListener(type,fn);this.listeners.push(()=>object.removeEventListener(type,fn));};
      listen(this.canvas,'webglcontextlost',event=>{event.preventDefault();
        if(generation===this.generation&&this.session===session&&!attempt.compatibility)this.lost('webgl_context_lost');});
      stage='webgl_context';this.gl=this.canvas.getContext('webgl2',{xrCompatible:true,alpha:false,antialias:false});
      if(!this.gl)throw new Error('unavailable');
      stage='make_xr_compatible';attempt.compatibility=true;
      try{await this.gl.makeXRCompatible();}finally{attempt.compatibility=false;}
      if(generation!==this.generation)throw new Error('unavailable');
      if(this.gl.isContextLost?.())throw new Error('unavailable');
      stage='reference_space';const space=await session.requestReferenceSpace('local');
      if(generation!==this.generation)throw new Error('unavailable');
      stage='xr_layer';const layer=new this.Layer(session,this.gl);session.updateRenderState({baseLayer:layer});
      stage='panel';
      this.space=space;this.layer=layer;this.panel=withGlState(this.gl,()=>this.panelFactory(this.gl));
      this.interaction.attach(session,space,this.panel);
      stage='secure_origin';const endpoint=new URL(this.origin);
      if(endpoint.protocol!=='https:')throw new Error('unavailable');
      stage='sdk_create_session';
      this.media=this.sdk.createSession({...options,gl:this.gl,referenceSpace:space,
        serverAddress:endpoint.hostname,serverPort:Number(endpoint.port||443),useSecureConnection:true,
        signalingResourcePath:'participant/media',telemetry:{enabled:false}},
        {onStreamStarted:()=>{
          if(generation!==this.generation||this.session!==session||this.attempt!==attempt||attempt.lossReported)return;
          this.streaming=true;
          this.notifyState('streaming',attempt);
          if(!attempt.streamReported){attempt.streamReported=true;
            this.recordEvent({event:'stream_started',trigger:null,error_present:false,error_name:null,code:null,reason_code:null,
              sdk_state:sdkState(this.media),stream_started:true,session_created:attempt.sessionCreated,
              cleanup:'not_applicable',cleanup_error_name:null},attempt);}
        },onStreamStopped:error=>{
          if(generation===this.generation&&this.session===session&&this.attempt===attempt)this.lost('sdk_stream_stopped',error);
        }});
      stage='sdk_connect';this.media.connect();
      if(generation!==this.generation)throw new Error('unavailable');
      stage='frame_schedule';this.frameId=session.requestAnimationFrame((time,frame)=>this.frame(time,frame,generation));
      this.notifyState(this.streaming?'streaming':'active',attempt);
    }catch(error){
      attempt.finishEntry();
      if(generation===this.generation){
        const primary={name:errorName(error)}; // Snapshot only the allowlisted name before cleanup.
        const factoryCode=stage==='sdk_create_session'?sdkFactoryCode(error):null;
        let cleanupError=null;try{await this.leave();}catch(failure){cleanupError=failure;}
        this.recordFailure(stage,primary,attempt,cleanupError);
        if(factoryCode!==null)this.recordEvent({kind:'sdk_factory',error_code:factoryCode},attempt);
      }
      throw error;
    }finally{attempt.finishEntry();if(this.attempt===attempt){this.starting=false;this.notifyState(this.state,attempt);}}
  }
  frame(time,frame,generation){
    if(generation!==this.generation||!this.session)return;
    try{
      if(['Disconnected','Disconnecting','Error'].includes(sdkState(this.media))){this.lost('sdk_state');return;}
      this.onFrame();const pose=frame.getViewerPose(this.space);
      this.interaction.frame(frame,pose,time);
      if(this.streaming&&this.media.state==='Connected'){
        this.media.sendTrackingStateToServer(time,frame);
        this.media.render(time,frame,this.layer);
      }
      if(finitePose(pose))withGlState(this.gl,()=>{
        this.panel.anchor(pose);this.panel.setContent(this.content(),this.interaction.focus);
        for(const view of pose.views){const viewport=this.layer.getViewport(view);if(viewport)this.panel.draw(view,viewport,this.layer);}
      });
      this.frameId=this.session.requestAnimationFrame((nextTime,nextFrame)=>this.frame(nextTime,nextFrame,generation));
    }catch(error){this.lost('frame',error);}
  }
  lost(trigger,error){
    if(!this.session&&!this.starting)return;
    const attempt=this.attempt;
    if(!attempt||attempt.generation!==this.generation||attempt.lossReported)return;
    attempt.lossReported=true;this.streaming=false;
    const present=error!==undefined&&error!==null;
    // Retain no callback payload or DOM event; latch before any optional callback.
    attempt.loss=Object.freeze({event:'view_loss',trigger,error_present:present,error_name:present?errorName(error):null,
      code:publicCode(error,'code'),reason_code:publicCode(error,'reasonCode'),sdk_state:sdkState(this.media),
      stream_started:attempt.streamReported,session_created:attempt.sessionCreated,cleanup:'pending',cleanup_error_name:null});
    const first=attempt.loss,frameError=trigger==='frame'?{name:first.error_name}:null;
    this.recordEvent(first,attempt);
    if(this.attempt!==attempt||this.generation!==attempt.generation)return;
    let callbackError=null;
    try{this.onLost();}catch(failure){callbackError=failure;}
    if(this.attempt!==attempt||this.generation!==attempt.generation)return;
    const settled=(cleanup,cleanupError)=>this.recordEvent({...first,event:'loss_cleanup',cleanup,
      cleanup_error_name:cleanupError===null?null:errorName(cleanupError)},attempt);
    void this.leave().then(
      ()=>{settled('complete',null);if(frameError)this.recordFailure('frame',frameError,attempt,callbackError);},
      failure=>{settled('failed',failure);if(frameError)this.recordFailure('frame',frameError,attempt,failure);});
  }
  cleanup(){
    if(this.attempt?.cleaned||(!this.attempt&&!this.session&&!this.starting))return;
    if(this.attempt)this.attempt.cleaned=true;
    this.starting=false;
    ++this.generation;const session=this.session;this.session=null;this.canvas.hidden=true;
    const frameId=this.frameId,media=this.media,panel=this.panel,removers=this.listeners.splice(0);
    this.frameId=this.media=this.panel=this.space=this.layer=this.gl=null;this.streaming=false;
    let failure;const release=action=>{try{action();}catch(error){failure??=error;}};
    if(session&&frameId!==null)release(()=>session.cancelAnimationFrame(frameId));
    release(()=>this.interaction.dispose());release(()=>this.onEnd());
    for(const remove of removers)release(remove);
    release(()=>media?.disconnect());release(()=>panel?.dispose());
    if(failure)throw failure;
  }
  leave(){
    const attempt=this.attempt;
    if(!attempt)return Promise.resolve();
    if(attempt.retirement)return attempt.retirement;
    this.retiring=true;
    let resolve,reject;
    attempt.retirement=new Promise((yes,no)=>{resolve=yes;reject=no;});
    // Publish the barrier before callbacks from resource disposal can reenter leave.
    this.notifyState('retiring',attempt);
    let failure;
    try{this.cleanup();}catch(error){failure=error;}
    const end=()=>attempt.session&&!attempt.ended?attempt.session.end():undefined;
    // Active sessions begin end synchronously; a pending request is retired when it resolves.
    let ending,endStarted=false,endFailure;
    if(attempt.session){endStarted=true;try{ending=Promise.resolve(end());}catch(error){endFailure=error;}}
    if(ending)ending=ending.catch(error=>{endFailure=error;});
    void (async()=>{
      await attempt.entryDone;
      if(ending)await ending;
      else if(!endStarted&&attempt.session)try{await end();}catch(error){endFailure=error;}
      // The UA can already have ended the session while its end event is queued.
      // Only that exact event proves the InvalidStateError race; other errors fail closed.
      if(endFailure&&!failure&&errorName(endFailure)==='InvalidStateError'&&attempt.endProof){
        await attempt.endProof;endFailure=null;
      }
      failure??=endFailure;
      try{attempt.removeEnd?.();}catch(error){failure??=error;}
      attempt.removeEnd=null;
      if(this.attempt===attempt){
        if(!failure)this.retiring=false;
        this.notifyState(failure?'retirement_failed':attempt.lossReported?'lost':'ended',attempt);
      }
      if(failure)reject(failure);else resolve();
    })();
    return attempt.retirement;
  }
}
