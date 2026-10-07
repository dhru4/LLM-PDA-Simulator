import test from 'node:test';
import assert from 'node:assert/strict';
import {validate,envelope,subprotocol} from '../protocol.js';
import {LifecycleClient} from '../lifecycle_client.js';
import {disconnectedView} from '../participant_client.js';

const sid='a'.repeat(32),grant='G'.repeat(43);
const view={...disconnectedView(),connected:true,scenarioLoaded:true,ready:true,startAllowed:true,resetAllowed:true,selected_id:'demo',reason:'none'};
class Socket {
  static instances=[];
  constructor(...args){this.args=args;this.sent=[];this.readyState=0;Socket.instances.push(this);}
  open(){this.readyState=1;this.onopen?.();}
  send(raw){this.sent.push(JSON.parse(raw));}
  deliver(raw){this.onmessage?.({data:raw});}
  close(){this.readyState=3;}
}
function client(extra={}){return new LifecycleClient({endpoint:'wss://localhost:9443/xr-control',clientId:'xr-client',grant,WebSocketClass:Socket,...extra});}
function response(request,payload,sequence=1,version=3){return JSON.stringify({version,type:'result',client_id:request.client_id,session_id:sid,request_id:request.request_id,sequence,payload});}
function outcome(command,extra={}){return {command,accepted:true,resulting_state:'RUNNING',reason:'none',audit:'durable',host_revision:2,status:view,...extra};}
async function connect(c){
  const pending=c.connect(),s=Socket.instances.at(-1);s.open();
  s.deliver(response(s.sent[0],{version:3,commands:['status','catalog','select','START','RESET','ABORT'],host_revision:1}));
  await pending;return s;
}
test('v3 explicit pin rejects mixed versions while legacy defaults stay exact',async()=>{
  assert.throws(()=>client({protocolVersion:2}));
  assert.equal(JSON.parse(envelope('status','xr-client',sid,sid,2,{})).version,1);
  const c=client(),s=await connect(c);assert.equal(s.args[1],subprotocol(3));
  const pending=c.start(),rejected=assert.rejects(pending,/invalid/);
  s.deliver(response(s.sent.at(-1),outcome('START'),2,2));await rejected;
  assert.deepEqual(c.view,disconnectedView());c.dispose();
});
test('accepted and rejected receipts resolve with exact command correlation',async()=>{
  const c=client(),s=await connect(c);
  let pending=c.start();s.deliver(response(s.sent.at(-1),outcome('START',{accepted:false,resulting_state:'READY',reason:'not_ready'}),2));
  const rejection=await pending;assert.equal(rejection.accepted,false);assert.equal(rejection.reason,'not_ready');assert.equal(c.socket,s);
  pending=c.start();s.deliver(response(s.sent.at(-1),outcome('START'),3));assert.equal((await pending).accepted,true);
  pending=c.reset();const invalid=assert.rejects(pending,/invalid/);s.deliver(response(s.sent.at(-1),outcome('ABORT'),4));
  await invalid;assert.deepEqual(c.view,disconnectedView());c.dispose();
});
test('truthful executed audit-failed receipt arrives before connection clears',async()=>{
  const views=[],c=client({onStatus:v=>views.push(v)}),s=await connect(c);
  const pending=c.start();s.deliver(response(s.sent.at(-1),outcome('START',{audit:'failed',reason:'audit_failed',status:{...view,ready:false,running:true,startAllowed:false,resetAllowed:false,reason:'not_ready'}}),2));
  const result=await pending;assert.equal(result.accepted,true);assert.equal(result.audit,'failed');assert.equal(result.resulting_state,'RUNNING');
  assert.equal(c.socket,null);assert.deepEqual(c.view,disconnectedView());assert.ok(views.some(v=>v.running));c.dispose();
});
test('reset abort rejection stays connected; accepted final receipt closes',async()=>{
  for(const command of ['RESET','ABORT']){
    const c=client(),s=await connect(c);let pending=c.request(command,{host_revision:1});
    s.deliver(response(s.sent.at(-1),outcome(command,{accepted:false,resulting_state:'UNAVAILABLE',reason:'unavailable'}),2));
    assert.equal((await pending).accepted,false);assert.equal(c.socket,s);
    pending=c.request(command,{host_revision:2});s.deliver(response(s.sent.at(-1),outcome(command,{resulting_state:command==='RESET'?'READY':'ABORTED'}),3));
    assert.equal((await pending).accepted,true);assert.equal(c.socket,null);c.dispose();
  }
});
test('disconnect loses unknown receipt without retry or cached readiness on reconnect',async()=>{
  const c=client(),s=await connect(c);const oldReader=s.onmessage;
  const pending=c.start(),rejected=assert.rejects(pending,/unavailable/);const next=await connect(c);await rejected;
  assert.equal(next.sent.length,1);assert.equal(next.sent[0].type,'hello');assert.equal(c.view.ready,false);
  oldReader({data:response(s.sent.at(-1),outcome('START'),2)});assert.equal(c.view.ready,false);assert.equal(c.socket,next);c.dispose();
});
test('all receipt fields and resource failures are bounded and safe',()=>{
  const request=JSON.parse(envelope('START','xr-client',sid,sid,2,{host_revision:1},3));
  for(const [key,value] of [['accepted',1],['command','select'],['audit','pending'],['resulting_state','ARMED'],['reason','raw exception'],['path','C:/secret'],['server_receive_utc_ns','123']]){
    assert.throws(()=>validate(response(request,{...outcome('START'),[key]:value}),true,3));
  }
  for(const reason of ['cancelled','audit_unavailable','audit_failed','stale','replay','limit'])
    validate(response(request,outcome('START',{accepted:false,reason})),true,3);
  for(const version of [1,2])assert.throws(()=>validate(response(request,outcome('START'),1,version),true,version));
});
