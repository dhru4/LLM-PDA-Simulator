import test from 'node:test';
import assert from 'node:assert/strict';
import {validate, envelope, SUBPROTOCOL} from '../protocol.js';
import {WssTransport} from '../wss_transport.js';

const grant='G'.repeat(43), sid='a'.repeat(32);
function response(request,payload,sequence=1,session=sid) {
  return JSON.stringify({version:1,type:'result',client_id:request.client_id,session_id:session,request_id:request.request_id,sequence,payload});
}
const status={host_revision:2,state:'ARMED',epoch:0,selected_id:'demo',ready:true};
class Socket {
  static instances=[];
  constructor(...args) { this.args=args; this.readyState=0; this.sent=[]; Socket.instances.push(this); }
  open() { this.readyState=1; this.onopen?.(); }
  send(raw) { this.sent.push(JSON.parse(raw)); }
  deliver(raw) { this.onmessage?.({data:raw}); }
  close() { this.readyState=3; }
}
function transport() { return new WssTransport({endpoint:'wss://localhost:9443/xr-control',clientId:'xr-client',grant,WebSocketClass:Socket}); }
async function connect(client) {
  const pending=client.connect(), socket=Socket.instances.at(-1); socket.open();
  const hello=socket.sent[0];
  socket.deliver(response(hello,{version:1,commands:['status','catalog','select','START','RESET','ABORT'],host_revision:1}));
  await pending; return socket;
}

test('standard browser constructor and authenticated first hello',async()=>{
  const client=transport(); const socket=await connect(client);
  assert.deepEqual(socket.args,['wss://localhost:9443/xr-control',SUBPROTOCOL]);
  const hello=socket.sent[0]; assert.equal(hello.type,'hello'); assert.equal(hello.session_id,null);
  assert.equal(hello.sequence,1); assert.equal(hello.payload.grant,grant);
  assert.equal(Object.keys(hello.payload).length,2); assert.match(hello.payload.client_nonce,/^[a-f0-9]{32}$/);
  assert.equal(socket.sent.length,1); client.dispose(); assert.equal(client.grant,'');
});

test('finite strict schemas, duplicate keys, newline IDs, lone surrogates and forbidden inputs',()=>{
  const valid=envelope('status','xr-client',sid,'b'.repeat(32),2,{});
  for (const text of [valid.replace('"version":1','"version":1,"version":1'), valid+'{}', '\ufeff'+valid,
      valid.replace('"version":1','"version":1.0'), valid.replace('"sequence":2','"sequence":2e0'),
      valid.replace('"payload":{}','"payload":{"x":1e999}'),valid.replace('"payload":{}','"payload":{"__proto__":{}}')]) assert.throws(()=>validate(text));
  for (const key of ['client_id','request_id','session_id']) {
    const message=JSON.parse(valid); message[key]+='\n'; assert.throws(()=>validate(JSON.stringify(message)));
  }
  const surrogate=JSON.parse(valid); surrogate.client_id='\ud800'; assert.throws(()=>validate(JSON.stringify(surrogate)));
  for (const type of ['gaze','exec','run','result']) assert.throws(()=>envelope(type,'xr-client',sid,'b'.repeat(32),2,{}));
  assert.throws(()=>envelope('START','xr-client',sid,'b'.repeat(32),2,{host_revision:true}));
  assert.throws(()=>envelope('hello','xr-client',null,'b'.repeat(32),1,{grant:grant+'\n',client_nonce:sid}));
});

test('request and session correlation; late results rejected',async()=>{
  const client=transport(),socket=await connect(client);
  const pending=client.request('status'); socket.deliver(response(socket.sent.at(-1),status,2));
  assert.equal((await pending).ready,true);
  socket.deliver(response(socket.sent.at(-1),status,3));
  assert.equal(client.socket,null); client.dispose();
});

test('one socket generation and reconnect never replays mutations',async()=>{
  const client=transport(),first=await connect(client);
  const oldReader=first.onmessage;
  const mutation=client.request('START',{host_revision:1});
  const rejected=assert.rejects(mutation,/unavailable/);
  const second=await connect(client); await rejected;
  assert.equal(first.readyState,3); assert.equal(first.onmessage,null);
  assert.equal(second.sent.length,1); assert.equal(second.sent[0].type,'hello');
  assert.notEqual(first.sent[0].payload.client_nonce,second.sent[0].payload.client_nonce);
  oldReader({data:response(first.sent.at(-1),status,2)});
  assert.equal(client.socket,second); client.dispose();
});

test('response shape must correspond to the pending command',async()=>{
  const client=transport(),socket=await connect(client);
  const pending=client.request('START',{host_revision:1});
  const rejected=assert.rejects(pending,/invalid/);
  socket.deliver(response(socket.sent.at(-1),{host_revision:2,entries:[],next_cursor:null},2));
  await rejected; assert.equal(client.socket,null); client.dispose();
});
