import assert from 'node:assert/strict';
import {XRView} from '../../../../../clients/xr_participant/media.js';
import {ParticipantApp} from '../../../../../clients/xr_participant/app.js';
import {writeFileSync} from 'node:fs';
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

const findings=[];
{
 const f=fixture();
 f.gl.makeXRCompatible=async()=>{
  const event=new Event('webglcontextlost',{cancelable:true});
  f.canvas.dispatchEvent(event);assert.equal(event.defaultPrevented,true);
  f.canvas.dispatchEvent(new Event('webglcontextrestored'));
 };
 let rejected=false;try{await f.view.enter({});}catch{rejected=true;}
 assert.equal(rejected,true);assert.equal(f.calls.includes('connect'),false);
 assert.equal(f.calls.filter(x=>x==='lost').length,1);
 findings.push({id:'P1',observation:'A cancelled webglcontextlost followed by restoration during successful makeXRCompatible ends XR and rejects entry before SDK connect.',calls:f.calls});
}
{
 const f=fixture();let finish,requests=0,oldBrowserSession=true;
 await f.view.enter({});
 f.session.end=()=>new Promise(resolve=>{finish=()=>{oldBrowserSession=false;resolve();};});
 f.view.navigatorObject.xr.requestSession=async()=>{requests++;if(oldBrowserSession)throw Object.assign(Error('old immersive session pending'),{name:'InvalidStateError'});return f.session;};
 const pending=f.view.leave();
 assert.equal(f.view.session,null);assert.equal(f.view.starting,false);
 await assert.rejects(f.view.enter({}),{name:'InvalidStateError'});
 assert.equal(requests,1);finish();await pending;
 findings.push({id:'P2',observation:'While old session.end is unresolved, enter invokes requestSession again instead of locally withholding new immersive ownership.',requestsBeforeOldEnd:requests});
}
{
 const f=fixture();let ends=0,losses=0;
 f.view.onEnd=()=>ends++;f.view.onLost=()=>losses++;
 await f.view.enter({});f.delegates.onStreamStarted();
 f.session.dispatchEvent(new Event('end'));
 assert.equal(ends,1);assert.equal(losses,0);assert.equal(f.view.session,null);
 findings.push({id:'P3',observation:'Unsolicited XR end cleans resources but only invokes onEnd; mount onEnd disposes developer controls without repainting page recovery.',ends,losses});
}
{
 const f=fixture();await f.view.enter({});f.delegates.onStreamStarted();
 let mutations=0;const interaction={cancel(){},source(){return {look:'lost',hand:'lost'};}};
 const client={status:{connected:true},mutate(){mutations++;}};
 const app=new ParticipantApp({client,interaction,view:f.view});
 await app.activate('exit');
 assert.equal(app.modal,null);assert.equal(f.view.session,f.session);assert.equal(mutations,0);
 findings.push({id:'P4',observation:'Existing webpage EXIT is suppressed while XR owns a session; it does not exit XR. A dedicated media-only Exit XR action is required.',mutations});
 await f.view.leave();
}
const result={kind:'research_production_import_probes',baseline:'71136991f7b30c70162c1819bf1faf988a3ecc78',originalQuestIncident:'UNKNOWN',physicalHardware:false,nativeRuntime:false,findings};
writeFileSync(new URL('./projection-probes.json',import.meta.url),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result,null,2));
