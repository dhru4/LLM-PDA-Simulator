import test from 'node:test';
import assert from 'node:assert/strict';
import {validate,envelope,subprotocol} from '../protocol.js';
import {ParticipantClient,disconnectedView} from '../participant_client.js';

const sid='a'.repeat(32),grant='G'.repeat(43);
const view={...disconnectedView(),connected:true,scenarioLoaded:true,ready:true,startAllowed:true,resetAllowed:true,selected_id:'demo',reason:'none'};
class Socket {
  static instances=[];
  constructor(...args) {this.args=args;this.readyState=0;this.sent=[];Socket.instances.push(this);}
  open() {this.readyState=1;this.onopen?.();}
  send(raw) {this.sent.push(JSON.parse(raw));}
  deliver(raw) {this.onmessage?.({data:raw});}
  close() {this.readyState=3;}
}
function client(extra={}) {return new ParticipantClient({endpoint:'wss://localhost:9443/xr-control',clientId:'xr-client',grant,WebSocketClass:Socket,...extra});}
function response(request,payload,sequence=1,type='result',version=2) {
  return JSON.stringify({version,type,client_id:request.client_id,session_id:sid,request_id:request.request_id,sequence,payload});
}
async function connect(c) {
  const pending=c.connect(),s=Socket.instances.at(-1);s.open();
  s.deliver(response(s.sent[0],{version:2,commands:['status','catalog','select','START','RESET','ABORT'],host_revision:1}));
  await pending;return s;
}
test('participant profile pinned and legacy envelope remains v1',async()=>{
  assert.equal(JSON.parse(envelope('status','xr-client',sid,sid,2,{})).version,1);
  assert.throws(()=>client({protocolVersion:1}));
  const c=client(),s=await connect(c);assert.equal(s.args[1],subprotocol(2));assert.equal(s.sent[0].version,2);
  const pending=c.status(),rejected=assert.rejects(pending,/invalid/);
  s.deliver(response(s.sent.at(-1),{outcome:'status',host_revision:2,status:view},2,'result',1));
  await rejected;assert.deepEqual(c.view,disconnectedView());c.dispose();
});
test('all v2 families strict safe fields and UTF8 scalar boundaries',()=>{
  const request=JSON.parse(envelope('status','xr-client',sid,sid,2,{},2));
  const families=[{version:2,commands:['status'],host_revision:1},{entries:[{id:'demo',label:'Approuvé',description:'Approved description'}],next_cursor:null,host_revision:1},{outcome:'status',host_revision:1,status:view}];
  for(const payload of families) {
    validate(response(request,payload),true,2);
    for(const key of ['state','epoch','participant_id','path','exception','hmi']) assert.throws(()=>validate(response(request,{...payload,[key]:'C:/private'}),true,2));
  }
  validate(response(request,{code:'load_failed',host_revision:1,status:view},1,'error'),true,2);
  for(const label of ['Notice: demo','Demo:example','Profile: approved','At 9:30 — démonstration'])
    validate(response(request,{entries:[{id:'demo',label,description:label}],next_cursor:null,host_revision:1}),true,2);
  for(const label of ['é'.repeat(81),'界'.repeat(54),'C:/secret','C:secret','https:secret','FILE:secret','use mailto:user','urn:private','data:text','custom://secret','bad\nlabel','bad\u202elabel','\ud800','<b>'])
    assert.throws(()=>validate(response(request,{entries:[{id:'demo',label}],next_cursor:null,host_revision:1}),true,2));
  for(const key of ['client_id','session_id','request_id']) for(const suffix of ['\n','\ud800']) {
    const invalid={...request,[key]:request[key]+suffix}; assert.throws(()=>validate(JSON.stringify(invalid),false,2));
  }
  const raw=response(request,families[2]);assert.throws(()=>validate(raw.replace('"version":2','"version":2,"version":2'),true,2));
  for(const key of ['ready','connected','startAllowed']) assert.throws(()=>validate(response(request,{outcome:'status',host_revision:1,status:{...view,[key]:1}}),true,2));
});
test('authoritative flags and catalog plain approved text',async()=>{
  const c=client(),s=await connect(c);let pending=c.status();
  const denied={...view,startAllowed:false,reason:'unauthorized'};
  s.deliver(response(s.sent.at(-1),{outcome:'status',host_revision:2,status:denied},2));await pending;
  assert.deepEqual(c.view,denied);assert.ok(Object.isFrozen(c.view));
  pending=c.catalog();const entries=[{id:'demo',label:'Approved',description:'Approved description'}];
  s.deliver(response(s.sent.at(-1),{entries,next_cursor:null,host_revision:2},3));assert.deepEqual((await pending).entries.map(entry=>({...entry})),entries);
  assert.deepEqual(c.view,denied);c.dispose();assert.deepEqual(c.view,disconnectedView());
});
test('mismatched outcome fails correlation and clears readiness',async()=>{
  for(const payload of [{outcome:'status',host_revision:2,status:view},{entries:[],next_cursor:null,host_revision:2}]) {
    const c=client(),s=await connect(c),pending=c.start(),rejected=assert.rejects(pending,/invalid/);
    s.deliver(response(s.sent.at(-1),payload,2));await rejected;assert.deepEqual(c.view,disconnectedView());c.dispose();
  }
});
test('loss reconnect late generation and closing receipt never replay readiness',async()=>{
  const observed=[],c=client({onStatus:v=>observed.push(v)}),s=await connect(c);
  let pending=c.status();s.deliver(response(s.sent.at(-1),{outcome:'status',host_revision:2,status:view},2));await pending;
  const oldReader=s.onmessage;pending=c.start();const rejected=assert.rejects(pending,/unavailable/);
  const connecting=c.connect();assert.deepEqual(c.view,disconnectedView());const next=Socket.instances.at(-1);next.open();
  next.deliver(response(next.sent[0],{version:2,commands:['status','RESET'],host_revision:3}));await connecting;await rejected;
  assert.equal(next.sent.length,1);assert.equal(c.view.ready,false);
  oldReader({data:response(s.sent.at(-1),{outcome:'started',host_revision:3,status:view},3)});assert.equal(c.view.ready,false);
  pending=c.reset();next.deliver(response(next.sent.at(-1),{outcome:'reset',host_revision:4,status:{...view,ready:false,startAllowed:false,selected_id:null}},2));
  assert.equal((await pending).outcome,'reset');assert.deepEqual(c.view,disconnectedView());
  assert.ok(observed.some(v=>v.connected&&v.selected_id===null&&!v.ready));c.dispose();
});
test('consumer exceptions cannot strand receipts or cleanup',async()=>{
  const c=client({onStatus(){throw new Error('consumer render failed');}}),s=await connect(c);
  const pending=c.status();s.deliver(response(s.sent.at(-1),{outcome:'status',host_revision:2,status:view},2));
  assert.equal((await pending).status.ready,true);c.dispose();assert.equal(c.socket,null);assert.deepEqual(c.view,disconnectedView());
});
