import {Panel,withGlState} from './panel.js';
import {finitePose} from './interaction.js';

// Media only: this owner has no command transport, study logger, or message channel.
export class XRView {
  constructor({canvas,interaction,content,onLost=()=>{},onEnd=()=>{},onFrame=()=>{},sdk=globalThis.CloudXR,
    navigatorObject=globalThis.navigator,Layer=globalThis.XRWebGLLayer,panelFactory=gl=>new Panel(gl),origin=globalThis.location?.origin}) {
    Object.assign(this,{canvas,interaction,content,onLost,onEnd,onFrame,sdk,navigatorObject,Layer,panelFactory,origin});
    this.session=null;this.media=null;this.panel=null;this.frameId=null;this.generation=0;this.listeners=[];this.starting=false;this.streaming=false;
  }
  async enter(options){
    if(this.session||this.starting)throw new Error('unavailable');
    this.starting=true;const generation=++this.generation;
    try{
      if(!this.navigatorObject?.xr||!this.sdk?.createSession)throw new Error('unavailable');
      const session=await this.navigatorObject.xr.requestSession('immersive-vr',{requiredFeatures:['local','hand-tracking']});
      if(generation!==this.generation){await session.end();throw new Error('unavailable');}
      this.session=session;this.canvas.hidden=false;
      const listen=(object,type,fn)=>{object.addEventListener(type,fn);this.listeners.push(()=>object.removeEventListener(type,fn));};
      listen(session,'end',()=>{this.cleanup();});
      listen(this.canvas,'webglcontextlost',event=>{event.preventDefault();this.lost();});
      this.gl=this.canvas.getContext('webgl2',{xrCompatible:true,alpha:false,antialias:false});
      if(!this.gl)throw new Error('unavailable');
      await this.gl.makeXRCompatible();
      const space=await session.requestReferenceSpace('local');
      if(generation!==this.generation)throw new Error('unavailable');
      const layer=new this.Layer(session,this.gl);session.updateRenderState({baseLayer:layer});
      this.space=space;this.layer=layer;this.panel=withGlState(this.gl,()=>this.panelFactory(this.gl));
      this.interaction.attach(session,space,this.panel);
      const endpoint=new URL(this.origin);
      if(endpoint.protocol!=='https:')throw new Error('unavailable');
      this.media=this.sdk.createSession({...options,gl:this.gl,referenceSpace:space,
        serverAddress:endpoint.hostname,serverPort:Number(endpoint.port||443),useSecureConnection:true,
        signalingResourcePath:'participant/media',telemetry:{enabled:false}},
        {onStreamStarted:()=>{if(generation===this.generation)this.streaming=true;},
          onStreamStopped:()=>{if(generation===this.generation)this.lost();}});
      this.media.connect();
      this.frameId=session.requestAnimationFrame((time,frame)=>this.frame(time,frame,generation));
    }catch(error){await this.leave();throw error;}finally{this.starting=false;}
  }
  frame(time,frame,generation){
    if(generation!==this.generation||!this.session)return;
    try{
      this.onFrame();const pose=frame.getViewerPose(this.space);
      this.interaction.frame(frame,pose,time);
      this.media.sendTrackingStateToServer(time,frame);
      if(this.streaming)this.media.render(time,frame,this.layer);
      if(finitePose(pose))withGlState(this.gl,()=>{
        this.panel.anchor(pose);this.panel.setContent(this.content(),this.interaction.focus);
        for(const view of pose.views){const viewport=this.layer.getViewport(view);if(viewport)this.panel.draw(view,viewport,this.layer);}
      });
      this.frameId=this.session.requestAnimationFrame((nextTime,nextFrame)=>this.frame(nextTime,nextFrame,generation));
    }catch{this.lost();}
  }
  lost(){if(!this.session&&!this.starting)return;try{this.onLost();}finally{void this.leave();}}
  cleanup(){
    ++this.generation;const session=this.session;this.session=null;this.canvas.hidden=true;
    if(session&&this.frameId!==null)session.cancelAnimationFrame(this.frameId);this.frameId=null;
    this.interaction.dispose();this.onEnd();for(const remove of this.listeners.splice(0))remove();
    const media=this.media;this.media=null;try{media?.disconnect();}finally{this.panel?.dispose();this.panel=null;this.space=this.layer=this.gl=null;this.streaming=false;}
  }
  async leave(){const session=this.session;this.cleanup();if(session)try{await session.end();}catch{}}
}
