export function finitePose(pose){return !!pose?.transform?.matrix&&pose.transform.matrix.length===16&&Array.from(pose.transform.matrix).every(Number.isFinite);}
export function validHand(frame,source,space){
  if(!source?.hand||!frame||!space)return false;
  let count=0;
  try{for(const joint of source.hand.values()){if(++count>25||!finitePose(frame.getJointPose(joint,space)))return false;}}
  catch{return false;}
  return count===25;
}

export class Interaction {
  constructor({activate,simulated=false,now=()=>performance.now()}) {
    this.activate=activate;this.simulated=simulated;this.now=now;
    this.focus=null;this.since=0;this.armed=null;this.pressed=false;this.pressSource=null;this.visible=true;this.hand=false;this.look=false;
    this.generation=0;this.listeners=[];this.started=0;this.ended=0;
  }
  attach(session,space,panel) {
    this.dispose();this.session=session;this.space=space;this.panel=panel;this.visible=true;
    const listen=(object,type,fn)=>{object.addEventListener(type,fn);this.listeners.push(()=>object.removeEventListener(type,fn));};
    listen(session,'selectstart',event=>this.press(event));
    listen(session,'selectend',event=>this.release(event));
    // Standalone select is deliberately ignored (IWER emits it before start).
    listen(session,'visibilitychange',()=>{this.visible=session.visibilityState==='visible';if(!this.visible)this.cancel();});
    listen(space,'reset',()=>this.cancel());
  }
  frame(frame,pose,time) {
    this.look=this.visible&&finitePose(pose);
    this.hand=this.look&&Array.from(frame.session.inputSources).some(source=>validHand(frame,source,this.space));
    const target=this.look?this.panel.hit(pose):null;
    if(!this.look||!this.hand){this.cancel();return;}
    if(target!==this.focus){this.cancel();this.focus=target;this.since=time;}
  }
  eligible(event) {
    try{return this.visible&&this.hand&&this.look&&finitePose(event.frame.getViewerPose(this.space))&&
      validHand(event.frame,event.inputSource,this.space)&&this.panel.hit(event.frame.getViewerPose(this.space))===this.focus;}
    catch{return false;}
  }
  press(event) {
    this.started++;
    if(!event.inputSource?.hand)return;
    if(this.pressed)return;
    this.pressed=true;this.pressSource=event.inputSource;
    if(this.eligible(event)&&this.focus&&this.now()-this.since>=250)
      this.armed={target:this.focus,source:event.inputSource,generation:this.generation};
  }
  release(event) {
    this.ended++;if(this.pressSource&&this.pressSource!==event.inputSource)return;
    const armed=this.armed;this.armed=null;this.pressed=false;this.pressSource=null;
    if(armed&&armed.source===event.inputSource&&armed.generation===this.generation&&armed.target===this.focus&&this.eligible(event))
      this.activate(armed.target);
  }
  // Cancellation revokes activation, but a held pinch must still be released.
  cancel(){this.armed=null;this.focus=null;this.since=0;this.generation++;}
  source(){return {eyes:'unavailable',look:this.look?(this.simulated?'simulated_head':'head'):'lost',hand:this.hand?(this.simulated?'simulated_hand':'hand'):'lost'};}
  dispose(){this.cancel();for(const remove of this.listeners.splice(0))remove();this.session=this.space=this.panel=null;this.pressed=false;this.pressSource=null;}
}

export function developerControls({device,region,interaction,documentObject=document}) {
  let yaw=0,pitch=0,frame=0,pressFrame=-1,releasing=false;const removers=[];
  const pose=()=>{const y=yaw*Math.PI/360,p=pitch*Math.PI/360;device.quaternion.set(Math.sin(p)*Math.cos(y),Math.sin(y)*Math.cos(p),-Math.sin(y)*Math.sin(p),Math.cos(y)*Math.cos(p));};
  const press=()=>{if(pressFrame>=0)return;pressFrame=frame;device.hands.right.updatePinchValue(1);};
  const release=()=>{if(pressFrame<0)return;if(frame<=pressFrame){releasing=true;return;}device.hands.right.updatePinchValue(0);pressFrame=-1;releasing=false;};
  const cancel=()=>{interaction.cancel();device.hands.right.updatePinchValue(0);pressFrame=-1;releasing=false;};
  const listen=(object,type,fn)=>{object.addEventListener(type,fn);removers.push(()=>object.removeEventListener(type,fn));};
  const status=documentObject.createElement('output');status.dataset.devDiagnostics='true';region.append(status);
  const actions={
    'Look left':()=>{yaw=Math.min(60,yaw+5);pose();},'Look right':()=>{yaw=Math.max(-60,yaw-5);pose();},
    'Look up':()=>{pitch=Math.min(45,pitch+5);pose();},'Look down':()=>{pitch=Math.max(-45,pitch-5);pose();},
    'Pinch press':press,'Pinch release':release,
    'Reset simulated pose':()=>{cancel();yaw=pitch=0;pose();},
    'Lose hand':()=>{cancel();device.hands.right.connected=false;device.hands.left.connected=false;},
    'Restore hand':()=>{device.hands.right.connected=true;device.hands.left.connected=true;},
    'Blur simulated view':()=>{cancel();device.updateVisibilityState('visible-blurred');},
    'Restore simulated view':()=>device.updateVisibilityState('visible'),
  };
  for(const [text,action] of Object.entries(actions)){const button=documentObject.createElement('button');button.textContent=text;region.append(button);listen(button,'click',action);}
  listen(documentObject,'keydown',event=>{
    if(event.repeat||['INPUT','TEXTAREA','SELECT'].includes(event.target?.tagName))return;
    const action={ArrowLeft:'Look left',ArrowRight:'Look right',ArrowUp:'Look up',ArrowDown:'Look down',p:'Pinch press',P:'Pinch press'}[event.key];
    if(action){event.preventDefault();actions[action]();}
  });
  listen(documentObject,'keyup',event=>{if((event.key==='p'||event.key==='P')&&!['INPUT','TEXTAREA'].includes(event.target?.tagName))release();});
  pose();
  return {frame(){frame++;if(releasing)release();status.textContent=JSON.stringify({frame,yaw,pitch,selectstart:interaction.started,selectend:interaction.ended,focus:interaction.focus});},
    cancel,dispose(){cancel();for(const remove of removers.splice(0))remove();region.replaceChildren();}};
}
