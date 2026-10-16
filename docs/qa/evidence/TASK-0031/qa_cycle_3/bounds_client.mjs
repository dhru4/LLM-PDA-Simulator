import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import {createRequire} from 'node:module';
import {envelope} from '../../../../../clients/xr_gateway/protocol.js';
const require=createRequire(import.meta.url),{ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8')),out=process.env.TASK31_QA_CASE_OUT,mode=process.env.TASK31_QA_CASE;
const rows=[],messages=[];let socket=null,sid=null,seq=1,revision=null;const nonce=()=>crypto.randomBytes(16).toString('hex'),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function save(){fs.writeFileSync(out+'/client.json',JSON.stringify({mode,provenance:'Diagnostic real WSS bounds/cancellation; production client integration tested separately',verifiedTLS:true,runtime:process.version,rows,messages},null,2));}
function record(name,value){rows.push({name,value,time:Date.now()});save();}
async function wait(fn,ms=12000){const end=Date.now()+ms;while(Date.now()<end){const r=fn();if(r)return r;await sleep(10);}throw new Error('bounded_wait_timeout');}
async function signal(name){fs.writeFileSync(out+'/'+name+'.json','{}');await wait(()=>fs.existsSync(out+'/'+name+'_done.json'));}
async function connect(){socket=new WS(`wss://${cfg.authority}/xr-control`,'llmpda.xr.control.v3',{origin:cfg.origins[0],perMessageDeflate:false});socket.on('error',e=>record('transport_error',{name:e.name,code:e.code??null}));socket.on('close',(code,reason)=>record('transport_close',{code,reason_bytes:reason.length}));socket.on('message',raw=>{const text=raw.toString();assert.ok(!text.includes(cfg.grant)&&!text.includes(cfg.catalog[0].context.participant_id));const m=JSON.parse(text);messages.push(m);save();});await wait(()=>socket.readyState===1);seq=1;sid=null;const hello=await request('hello',{grant:cfg.grant,client_nonce:nonce()});sid=hello.session_id;revision=hello.payload.host_revision;}
function send(type,payload){const id=nonce();socket.send(envelope(type,cfg.client_id,sid,id,seq++,payload,3));record('sent',{type,request_id:id,request_sequence:seq-1});return id;}
async function request(type,payload={}){const id=send(type,payload);return await wait(()=>messages.find(x=>x.request_id===id));}
async function close(){if(socket?.readyState<2)socket.close();await wait(()=>socket.readyState===3);}
try{
 await connect();const status=await request('status');revision=status.payload.host_revision;const selected=await request('select',{selection_id:'demo',host_revision:revision});assert.equal(selected.type,'result');await signal('prepare');revision=(await request('status')).payload.host_revision;
 if(mode==='RESET_pending'||mode==='ABORT_pending'){const r=await request('START',{host_revision:revision});assert.equal(r.payload.accepted,true);revision=(await request('status')).payload.host_revision;}
 await signal('armed');
 if(mode==='overload'){
  fs.writeFileSync(out+'/freeze.json','{}');await wait(()=>fs.existsSync(out+'/freeze_ready.json'));
  for(let n=0;n<33;n++){send('START',{host_revision:revision});await sleep(70);}await wait(()=>socket.readyState===3);
  await connect();send('START',{host_revision:revision});await wait(()=>socket.readyState===3);
  await connect();send('START',{host_revision:revision});await wait(()=>socket.readyState===3);fs.writeFileSync(out+'/freeze_complete.json','{}');await wait(()=>fs.existsSync(out+'/case_done.json'));record('PASS',true);
 }else{
  const type=mode.endsWith('_pending')?mode.split('_')[0]:'START';const id=send(type,{host_revision:revision});if(mode.endsWith('_pending'))send('START',{host_revision:revision});
  await wait(()=>fs.existsSync(out+'/blocked.json'));
  if(['disconnect','outcome_disconnect'].includes(mode)){await close();fs.writeFileSync(out+'/disconnected.json','{}');}
  await wait(()=>fs.existsSync(out+'/case_done.json'));
  if(mode==='ttl'){const r=await wait(()=>messages.find(x=>x.request_id===id));assert.equal(r.payload.accepted,false);assert.equal(r.payload.reason,'expired');assert.equal(r.payload.audit,'durable');}
  if(mode.endsWith('_pending')){const r=await wait(()=>messages.find(x=>x.request_id===id));assert.equal(r.payload.accepted,true);assert.equal(r.payload.command,type);assert.equal(r.payload.audit,'durable');}
  record('PASS',true);await close();
 }
}catch(e){record('FAIL',{message:e.message,stack:e.stack});process.exitCode=1;}finally{socket?.terminate();}
