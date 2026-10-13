import test from 'node:test';import assert from 'node:assert/strict';import {Interaction,validHand,developerControls} from '../interaction.js';import {Panel} from '../panel.js';
class Element {
 constructor(tagName='DIV'){this.tagName=tagName;this.dataset={};this.children=[];this.listeners=new Map();}
 addEventListener(type,fn){if(!this.listeners.has(type))this.listeners.set(type,new Set());this.listeners.get(type).add(fn);}
 removeEventListener(type,fn){this.listeners.get(type)?.delete(fn);}
 emit(type,values={}){for(const fn of this.listeners.get(type)||[])fn({target:this,preventDefault(){},...values});}
 append(child){this.children.push(child);}replaceChildren(){this.children=[];}createElement(tag){return new Element(tag.toUpperCase());}
}
function quaternion(yaw,pitch){const y=yaw*Math.PI/360,p=pitch*Math.PI/360;return [Math.sin(p)*Math.cos(y),Math.sin(y)*Math.cos(p),-Math.sin(y)*Math.sin(p),Math.cos(y)*Math.cos(p)];}
function geometryDevice(){
 const effects=[],device={q:quaternion(5,-5),position:{x:0,y:1.6,z:0},hands:{}};
 device.quaternion={set(...q){device.q=q;effects.push('pose');}};
 for(const side of ['right','left'])device.hands[side]={connected:true,updatePinchValue(value){effects.push(['pinch',side,value]);}};
 device.updateVisibilityState=value=>effects.push(['visibility',value]);
 device.pose=()=>{const [x,y,z,w]=device.q,{position:p}=device;return {transform:{matrix:[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w),0,2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w),0,2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y),0,p.x,p.y,p.z,1]}};};
 return {device,effects};
}
function geometryPanel(pose){
 const panel=Object.create(Panel.prototype);Object.assign(panel,{model:null,width:1,height:.75,buttons:[],canvas:{},context:{clearRect(){},fillRect(){},fillText(){},measureText:s=>({width:s.length*10})},gl:{activeTexture(){},bindTexture(){},pixelStorei(){},texImage2D(){}}});
 panel.anchor(pose);panel.setContent({title:'Confirm',buttons:[{id:'confirm',label:'Confirm'},{id:'cancel',label:'Cancel'}]});return panel;
}
function geometricGeneration(device,doc=new Element('DOCUMENT')){
 let time=0;const activated=[],session=new EventTarget(),space=new EventTarget(),region=new Element();session.visibilityState='visible';
 const source={hand:new Map(Array.from({length:25},(_,i)=>[i,{}]))};session.inputSources=[source];
 const frame={session,getViewerPose:()=>device.pose(),getJointPose:()=>device.pose()};
 const input=new Interaction({activate:id=>activated.push(id),simulated:true,now:()=>time});
 const controls=developerControls({device,region,interaction:input,documentObject:doc});const panel=geometryPanel(device.pose());input.attach(session,space,panel);
 return {device,doc,region,input,controls,panel,frame,source,session,space,activated,
  click(label){region.children.find(e=>e.textContent===label).emit('click');},
  tick(t){time=t;controls.frame();input.frame(frame,frame.getViewerPose(),t);},
  event(type){const e=new Event(type);Object.assign(e,{frame,inputSource:source});session.dispatchEvent(e);},
  dispose(){controls.dispose();input.dispose();}};
}
test('developer_controls_initialize_retained_pose_before_new_anchor',()=>{
 const {device,effects}=geometryDevice(),position={...device.position},f=geometricGeneration(device);
 assert.deepEqual(effects,['pose']);assert.ok(device.q.slice(0,3).every(value=>value===0));assert.equal(device.q[3],1);
 assert.deepEqual(device.position,position);assert.equal(device.hands.right.connected,true);assert.equal(device.hands.left.connected,true);
 assert.equal(f.panel.model[8],0);f.tick(0);const counters=JSON.parse(f.region.children[0].textContent);assert.equal(counters.yaw,0);assert.equal(counters.pitch,0);assert.deepEqual(f.activated,[]);f.dispose();
});
test('post_abort_reentry_confirm_targets_current_neutral_anchor_and_pinches_once',()=>{
 const {device}=geometryDevice(),first=geometricGeneration(device);first.click('Look left');first.click('Look down');first.tick(0);first.tick(300);
 first.event('selectstart');first.event('selectend');assert.deepEqual(first.activated,['confirm']);const retiredButton=first.region.children.find(e=>e.textContent==='Look left');first.dispose();
 // Retaining the old heading without initialization anchors the center ray in the modal gap.
 const uninitialized=geometryPanel(device.pose());assert.equal(uninitialized.hit(device.pose()),null);
 const second=geometricGeneration(device,first.doc);retiredButton.emit('click');first.event('selectstart');first.event('selectend');
 second.click('Look left');second.click('Look down');assert.equal(second.panel.hit(device.pose()),'confirm');second.tick(0);
 second.event('selectstart');second.event('selectend');assert.deepEqual(second.activated,[]); // Dwell remains mandatory.
 second.tick(300);assert.equal(second.input.focus,'confirm');assert.equal(validHand(second.frame,second.source,second.space),true);
 second.event('selectstart');second.event('selectstart');second.event('selectend');second.event('selectend');assert.deepEqual(second.activated,['confirm']);
 assert.deepEqual(first.activated,['confirm']);second.dispose();assert.equal(first.input.listeners.length,0);assert.equal(second.input.listeners.length,0);
});
test('developer_pose_click_and_keyboard_share_actions_and_dispose_ownership',()=>{
 const a=geometryDevice(),b=geometryDevice(),click=geometricGeneration(a.device),key=geometricGeneration(b.device);
 click.click('Look left');click.click('Look down');key.doc.emit('keydown',{key:'ArrowLeft'});key.doc.emit('keydown',{key:'ArrowDown'});assert.deepEqual(a.device.q,b.device.q);
 const q=[...b.device.q];key.doc.emit('keydown',{key:'ArrowLeft',repeat:true});for(const tagName of ['INPUT','TEXTAREA','SELECT'])key.doc.emit('keydown',{key:'ArrowLeft',target:{tagName}});assert.deepEqual(b.device.q,q);
 const retired=key.region.children.find(e=>e.textContent==='Look left');key.click('Pinch press');key.dispose();assert.deepEqual(b.effects.at(-1),['pinch','right',0]);
 const next=geometricGeneration(b.device,key.doc),neutral=[...b.device.q];retired.emit('click');key.event('selectstart');key.event('selectend');assert.deepEqual(b.device.q,neutral);assert.deepEqual(next.activated,[]);
 next.doc.emit('keydown',{key:'ArrowLeft'});assert.deepEqual(b.device.q,quaternion(5,0));next.dispose();const ended=[...b.device.q];next.doc.emit('keydown',{key:'ArrowLeft'});assert.deepEqual(b.device.q,ended);click.dispose();
});
test('reentry_confirm_invalid_or_lost_input_never_activates',()=>{
 for(const boundary of ['pose','hand','visibility','generation','target','held']){
  const {device}=geometryDevice(),f=geometricGeneration(device);f.click('Look left');f.click('Look down');f.tick(0);f.tick(300);assert.equal(f.input.focus,'confirm');f.event('selectstart');
  if(boundary==='pose'){f.frame.getViewerPose=()=>null;f.tick(400);}
  if(boundary==='hand'){f.frame.getJointPose=()=>null;f.tick(400);}
  if(boundary==='visibility'){f.session.visibilityState='hidden';f.session.dispatchEvent(new Event('visibilitychange'));}
  if(boundary==='generation')f.space.dispatchEvent(new Event('reset'));
  if(boundary==='target'){f.click('Look right');f.click('Look right');f.tick(400);assert.equal(f.input.focus,'cancel');}
  if(boundary==='held'){f.input.cancel();f.tick(400);f.tick(700);f.event('selectstart');}
  f.event('selectend');assert.deepEqual(f.activated,[],boundary);f.dispose();
 }
});
function fixture(simulated=false){let time=0,target='demo';const activated=[],session=new EventTarget(),space=new EventTarget();session.visibilityState='visible';const source={hand:new Map(Array.from({length:25},(_,i)=>[i,{}]))};session.inputSources=[source];const pose={transform:{matrix:[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]}};const frame={session,getViewerPose:()=>pose,getJointPose:()=>pose};const input=new Interaction({activate:id=>activated.push(id),simulated,now:()=>time});input.attach(session,space,{hit:()=>target});return {input,activated,source,frame,pose,session,space,event:{frame,inputSource:source},tick(t=300){time=t;input.frame(frame,pose,t);},target(x){target=x;}};}
test('stable_head_focus_requires_current_hand_pinch_and_release',()=>{const f=fixture();f.tick(0);f.input.press(f.event);f.input.release(f.event);assert.equal(f.activated.length,0);f.tick();f.input.press(f.event);f.input.press(f.event);assert.equal(f.activated.length,0);f.input.release(f.event);f.input.release(f.event);assert.deepEqual(f.activated,['demo']);f.input.dispose();});
test('eye_head_simulated_lost_sources_remain_distinct_and_local',()=>{const real=fixture(),sim=fixture(true);real.tick();sim.tick();assert.deepEqual(real.input.source(),{eyes:'unavailable',look:'head',hand:'hand'});assert.equal(sim.input.source().look,'simulated_head');sim.input.frame(sim.frame,null,500);assert.equal(sim.input.source().look,'lost');assert.equal(sim.input.source().hand,'lost');sim.pose.transform.matrix[0]=NaN;assert.equal(validHand(sim.frame,sim.source,sim.space),false);assert.equal(real.activated.length,0);});
test('focus_loss_modal_cancel_and_controller_sources_send_zero_commands',()=>{const f=fixture();f.tick(0);f.tick();f.input.press(f.event);f.input.cancel();f.tick(400);f.tick(800);f.input.press(f.event);f.input.release(f.event);assert.equal(f.activated.length,0);f.input.press({frame:f.frame,inputSource:{}});f.input.release({frame:f.frame,inputSource:{}});assert.equal(f.activated.length,0);f.input.press(f.event);f.session.visibilityState='hidden';f.session.dispatchEvent(new Event('visibilitychange'));f.input.release(f.event);assert.equal(f.activated.length,0);f.input.dispose();});
test('catalog_changes_clear_armed_selection',()=>{const f=fixture();f.tick(0);f.tick();f.input.press(f.event);f.input.cancel();f.target('other');f.tick(500);f.tick(800);f.input.press(f.event);f.input.release(f.event);assert.deepEqual(f.activated,[]);f.input.press(f.event);f.input.release(f.event);assert.deepEqual(f.activated,['other']);f.space.dispatchEvent(new Event('reset'));assert.equal(f.input.focus,null);});
