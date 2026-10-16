import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import tls from 'node:tls';import net from 'node:net';import {createRequire} from 'node:module';
import {LifecycleClient} from '../../../../../clients/xr_gateway/lifecycle_client.js';
import {envelope,subprotocol} from '../../../../../clients/xr_gateway/protocol.js';
const SUBPROTOCOL=subprotocol(3);const require=createRequire(import.meta.url);const {ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8'));const out=process.env.TASK31_QA_OUT;const url=`wss://${cfg.authority}/xr-control`;const rows=[];const sockets=new Set();let actionId=0;let currentTest='setup';
const sleep=ms=>new Promise(r=>setTimeout(r,ms));const nonce=()=>crypto.randomBytes(16).toString('hex');
function record(name,value){rows.push({name,value,time:Date.now()});fs.writeFileSync(out+'/client.json',JSON.stringify({runtime:process.version,tlsVerification:true,browserOrHeadset:false,rows},null,2));}
function timeout(p,ms=5000){return new Promise((resolve,reject)=>{const t=setTimeout(()=>reject(new Error('timeout')),ms);p.then(v=>{clearTimeout(t);resolve(v);},e=>{clearTimeout(t);reject(e);});});}
function closed(s,ms=4500){if(s.destroyed||s.readyState===3)return Promise.resolve();return timeout(new Promise(r=>s.once('close',r)),ms);}
function received(s){return timeout(new Promise((resolve,reject)=>{s.once('message',data=>resolve(JSON.parse(data.toString())));s.once('error',()=>reject(new Error('socket_error')));}));}
function openWs(options={}){return timeout(new Promise((resolve,reject)=>{const s=new WS(options.url||url,options.protocol||SUBPROTOCOL,{origin:cfg.origins[0],perMessageDeflate:false,...options});sockets.add(s);s.on('error',()=>{});s.once('open',()=>resolve(s));s.once('error',()=>reject(new Error('upgrade_rejected')));}),4500);}
function msg(type,sid,seq,payload={},id=nonce()){return envelope(type,cfg.client_id,sid,id,seq,payload,3);}
async function enroll(s,grant=cfg.grant){const p=received(s);s.send(msg('hello',null,1,{grant,client_nonce:nonce()}));const reply=await p;assert.equal(reply.type,'result');return reply;}
async function closeWs(s){if(s.readyState<2)s.close();await closed(s);sockets.delete(s);await sleep(250);}
function beginLocal(action){const id=++actionId;fs.writeFileSync(out+`/action_${id}.json`,JSON.stringify({action}));return id;}
async function waitLocal(id){for(let n=0;n<1000;n++){const p=out+`/action_${id}_result.json`;if(fs.existsSync(p)){const r=JSON.parse(fs.readFileSync(p));assert.equal(r.pass,true,JSON.stringify(r));return r;}await sleep(30);}throw new Error('native_action_timeout');}
async function local(action){const r=await waitLocal(beginLocal(action));record('local_'+action,r);return r;}
async function ready(id){for(let i=0;i<150;i++){if(fs.existsSync(out+`/action_${id}_ready.json`))return;await sleep(10);}throw new Error('busy_signal_timeout');}
async function test(name,fn){currentTest=name;await sleep(350);const start=Date.now();await fn();record(name,{pass:true,elapsed_ms:Date.now()-start});}
async function rawTls(){return timeout(new Promise((resolve,reject)=>{const s=tls.connect({host:'localhost',port:cfg.port,servername:'localhost'});sockets.add(s);s.on('error',()=>{});s.once('secureConnect',()=>{assert.equal(s.authorized,true);resolve(s);});s.once('error',()=>reject(new Error('tls_error')));}));}
function header(extra='',path='/xr-control'){return `GET ${path} HTTP/1.1\r\nHost: ${cfg.authority}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: ${crypto.randomBytes(16).toString('base64')}\r\nSec-WebSocket-Version: 13\r\nOrigin: ${cfg.origins[0]}\r\nSec-WebSocket-Protocol: ${SUBPROTOCOL}\r\n${extra}\r\n`;}
async function rawUpgrade(){const s=await rawTls();const p=timeout(new Promise(r=>{let data='';function f(d){data+=d.toString();if(data.includes('\r\n\r\n')){s.off('data',f);r(data);}}s.on('data',f);}));s.write(header());assert.match(await p,/^HTTP\/1\.1 101 /);s.on('data',()=>{});return s;}
class Adapter extends WS{constructor(u,p){super(u,p,{origin:cfg.origins[0],perMessageDeflate:false});}}
let client=null;
async function connect(){client=new LifecycleClient({endpoint:url,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter});record('production_hello',await client.connect());await sleep(150);}
async function req(type,payload={}){await sleep(120);const r=await client.request(type,payload);record(type,r);return r;}
async function select(id){const s=await req('status');await req('select',{selection_id:id,host_revision:s.host_revision});}
async function start(){await local('prepare');const s=await req('status');assert.equal(s.status.ready,true);const r=await req('START',{host_revision:s.host_revision});assert.equal(r.status.running,true);}
try{
 await local('sentinel_begin');
 await test('wrong_origin',async()=>{await assert.rejects(openWs({origin:'https://invalid.local'}));});
 await test('wrong_path',async()=>{await assert.rejects(openWs({url:url+'?grant=forbidden'}));});
 await test('compression_offer',async()=>{await assert.rejects(openWs({perMessageDeflate:true}));});
 await test('wrong_subprotocol',async()=>{await assert.rejects(openWs({protocol:'invalid.protocol'}));});
 await test('legacy_subprotocol_no_downgrade',async()=>{await assert.rejects(openWs({protocol:'llmpda.xr.control.v1'}));});
 await test('mixed_subprotocol_no_downgrade',async()=>{await assert.rejects(openWs({protocol:['llmpda.xr.control.v2','llmpda.xr.control.v1']}));});
 await test('legacy_envelope_rejected',async()=>{const s=await openWs();const p=closed(s);s.send(envelope('hello',cfg.client_id,null,nonce(),1,{grant:cfg.grant,client_nonce:nonce()},1));await p;});
 await test('duplicate_origin_header',async()=>{const s=await rawTls();const p=closed(s);s.on('data',()=>{});s.write(header(`Origin: ${cfg.origins[0]}\r\n`));await p;});
 await test('header_line_bound',async()=>{const s=await rawTls();const p=closed(s);s.on('data',()=>{});s.write(header('X-Long: '+'x'.repeat(4097)+'\r\n'));await p;});
 await test('plaintext_rejected',async()=>{const s=net.connect({host:'127.0.0.1',port:cfg.port});sockets.add(s);s.on('error',()=>{});const p=closed(s);s.write(header());await p;});
 await test('wrong_grant',async()=>{const s=await openWs();const p=closed(s);s.send(msg('hello',null,1,{grant:'A'.repeat(43),client_nonce:nonce()}));await p;});
 await test('unauthenticated_status',async()=>{const s=await openWs();const p=closed(s);s.send(msg('status','1'.repeat(32),1,{}));await p;});
 await test('second_client_no_displacement',async()=>{const a=await openWs();const first=await enroll(a);const b=await openWs();const end=closed(b);b.send(msg('hello',null,1,{grant:cfg.grant,client_nonce:nonce()}));await end;const reply=received(a);a.send(msg('status',first.session_id,2,{}));assert.equal((await reply).type,'result');await closeWs(a);});
 await test('forbidden_outer_event',async()=>{const s=await openWs();await enroll(s);const p=closed(s);s.send(JSON.stringify({type:'task31.qa.forbidden',payload:{marker:'network'}}));await p;});
 await test('unknown_path_method_payload',async()=>{const s=await openWs();const h=await enroll(s);const p=closed(s);const raw=JSON.parse(msg('START',h.session_id,2,{host_revision:h.payload.host_revision}));raw.payload.method='trigger_tor';raw.payload.path='/World/WizardVehicle1/Vehicle';s.send(JSON.stringify(raw));await p;});
 await test('authenticated_lifecycle_replay',async()=>{const s=await openWs();const h=await enroll(s);const raw=msg('START',h.session_id,2,{host_revision:h.payload.host_revision});const reply=received(s);s.send(raw);const denied=(await reply).payload;assert.equal(denied.accepted,false);assert.equal(denied.reason,'not_ready');const end=closed(s);s.send(raw);await end;record('lifecycle_replay_request',{request_id:JSON.parse(raw).request_id,session_id:h.session_id});});
 await test('authenticated_wrong_session',async()=>{const s=await openWs();const h=await enroll(s);const end=closed(s);const raw=msg('START','f'.repeat(32),2,{host_revision:h.payload.host_revision});s.send(raw);await end;record('wrong_session_provenance',{request_id:JSON.parse(raw).request_id,trusted_session:h.session_id});});
 await test('replay_request_rejected',async()=>{const s=await openWs();const h=await enroll(s);const wire=msg('status',h.session_id,2,{});const r=received(s);s.send(wire);await r;const p=closed(s);s.send(wire);await p;});
 await test('binary_rejected',async()=>{const s=await openWs();const p=closed(s);s.send(Buffer.from('{}'));await p;});
 await test('fragment_rejected',async()=>{const s=await openWs();const p=closed(s);s.send('{',{fin:false});await p;});
 await test('over_wire_bytes',async()=>{const s=await openWs();const p=closed(s);s.send('x'.repeat(2049));await p;});
 await test('duplicate_json_keys',async()=>{const s=await openWs();const p=closed(s);s.send(msg('hello',null,1,{grant:cfg.grant,client_nonce:nonce()}).replace('"version":3','"version":3,"version":3'));await p;});
 await test('nested_payload_rejected',async()=>{const s=await openWs();const h=await enroll(s);const p=closed(s);const raw=JSON.parse(msg('status',h.session_id,2,{}));raw.payload={a:{b:{c:{d:1}}}};s.send(JSON.stringify(raw));await p;});
 await test('payload_byte_limit',async()=>{const s=await openWs();const h=await enroll(s);const p=closed(s);const raw=JSON.parse(msg('status',h.session_id,2,{}));raw.payload={padding:'x'.repeat(1025)};s.send(JSON.stringify(raw));await p;});
 await test('declared_huge_frame',async()=>{const s=await rawUpgrade();const p=closed(s);const h=Buffer.alloc(14);h[0]=0x81;h[1]=0xff;h.writeBigUInt64BE(0x7fffffffffffffffn,2);s.write(h);await p;});
 await test('incomplete_frame_deadline',async()=>{const s=await rawUpgrade();const p=closed(s);const t=Date.now();s.write(Buffer.from([0x81,0xe4,0,0,0,0,0x7b]));await p;assert.ok(Date.now()-t>=1700);});
 await test('http_slow_deadline',async()=>{const s=await rawTls();const p=closed(s);const t=Date.now();s.write('G');await p;assert.ok(Date.now()-t>=2700);});
 await test('hello_deadline',async()=>{const s=await openWs();const t=Date.now();await closed(s);assert.ok(Date.now()-t>=2700);});
 await test('authenticated_idle_deadline',async()=>{const s=await openWs();await enroll(s);const t=Date.now();await closed(s,34000);assert.ok(Date.now()-t>=29000);});
 await test('two_pre_tls_slots',async()=>{const a=net.connect({host:'127.0.0.1',port:cfg.port}),b=net.connect({host:'127.0.0.1',port:cfg.port});for(const s of [a,b]){sockets.add(s);s.on('error',()=>{});}await sleep(150);const c=net.connect({host:'127.0.0.1',port:cfg.port});sockets.add(c);c.on('error',()=>{});await closed(c,1000);await local('two_slots');a.destroy();b.destroy();await sleep(300);});
 await test('control_frame_rate',async()=>{const s=await openWs();const p=closed(s);for(let n=0;n<12;n++)s.ping('x');await p;});
 await test('application_rate',async()=>{const s=await openWs();const h=await enroll(s);const p=closed(s);for(let n=2;n<18;n++)s.send(msg('status',h.session_id,n,{}));await p;});
 await test('queue_ttl',async()=>{const s=await openWs();const h=await enroll(s);const id=beginLocal('busy_ttl');await ready(id);const reply=received(s);const raw=JSON.parse(msg('START',h.session_id,2,{host_revision:h.payload.host_revision}));raw.timestamp={clock_domain:'browser_monotonic_ms',value:999999};s.send(JSON.stringify(raw));const denial=(await reply).payload;assert.equal(denial.reason,'expired');assert.equal(denial.accepted,false);assert.equal(denial.audit,'durable');const timing=await waitLocal(id);record('receive_clock_delayed_owner',{request_id:raw.request_id,...timing.result});await closeWs(s);});
 await test('queue_capacity',async()=>{const s=await openWs();const h=await enroll(s);const id=beginLocal('busy_queue');await ready(id);const end=closed(s,4500);for(let n=2;n<=34;n++){s.send(msg('status',h.session_id,n,{}));await sleep(65);}await end;await waitLocal(id);});
 await local('sentinel_finish');
 await local('permissions_status_only');
 await test('explicit_command_permissions',async()=>{const s=await openWs();const h=await enroll(s);assert.deepEqual(h.payload.commands,['status']);const r=received(s);s.send(msg('START',h.session_id,2,{host_revision:h.payload.host_revision}));const denial=(await r).payload;assert.equal(denial.command,'START');assert.equal(denial.accepted,false);assert.equal(denial.audit,'durable');assert.equal(denial.reason,'unauthorized');await closeWs(s);});
 await local('permissions_restore');
 for(let cycle=0;cycle<3;cycle++){
  currentTest='native_cycle_'+cycle;await connect();await select(cycle===0?'visual':'demo');await start();
  if(cycle===0){await local('wait_hmi');const s=await req('status');await req('RESET',{host_revision:s.host_revision});await local('assert_reset');}
  else if(cycle===1){await local('wait_lead_brake');await local('local_reset');await assert.rejects(client.request('START',{host_revision:client.hostRevision}));record('local_reset_stale_rejected',true);}
  else{const s=await req('status');await req('ABORT',{host_revision:s.host_revision});await local('assert_abort');}
  client.dispose();client=null;await sleep(250);await local('reenable');record('lifecycle_cycle_'+cycle,true);
 }
 await connect();await select('demo');await local('local_reprepare');await assert.rejects(client.request('START',{host_revision:client.hostRevision}));client.dispose();client=null;
 await connect();await local('stage_loss');await assert.rejects(client.request('status'));client.dispose();client=null;await local('stage_reopen');
 await connect();await select('control');await start();await sleep(500);const s=await req('status');await req('RESET',{host_revision:s.host_revision});await local('confidence');client.dispose();client=null;
 record('PASS',true);
}catch(error){record('FAIL',{test:currentTest,message:error.message,stack:error.stack});process.exitCode=1;}finally{if(client)client.dispose();for(const s of sockets){try{if(typeof s.terminate==='function')s.terminate();else s.destroy();}catch{}}}


