import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {LifecycleClient} from '../../../../../clients/xr_gateway/lifecycle_client.js';
import {validate} from '../../../../../clients/xr_gateway/protocol.js';
const require=createRequire(import.meta.url);const {ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8'));const out=process.env.TASK31_QA_OUT;const post=process.env.TASK31_AUDIT_FAULT==='fault_post';const rows=[],transport=[];let client,action=0,phase='initial',connection=0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function save(){fs.writeFileSync(out+'/client.json',JSON.stringify({runtime:process.version,verifiedTLS:true,mode:post?'post':'pre',rows,transport},null,2));}
function record(name,value){rows.push({name,value,time:Date.now()});save();}
class Adapter extends WS{
 constructor(u,p){assert.equal(p,'llmpda.xr.control.v3');super(u,p,{origin:cfg.origins[0],perMessageDeflate:false});this.qaId=++connection;this.qaClose=null;
  this.on('message',raw=>{const s=raw.toString();assert.ok(!s.includes(cfg.grant)&&!s.includes('QA_PRIVATE')&&!s.includes(cfg.catalog[0].context.participant_id));const m=validate(s,true,3);transport.push({connection:this.qaId,event:'message',type:m.type,request_id:m.request_id,code:m.payload.code??null,command:m.payload.command??null,bytes:raw.length,time:Date.now()});save();});
  this.on('close',(code,reason)=>{this.qaClose={connection:this.qaId,event:'close',code,reason_bytes:reason.length,time:Date.now()};transport.push(this.qaClose);save();});
  this.on('error',e=>{transport.push({connection:this.qaId,event:'error',name:e.name,code:typeof e.code==='string'?e.code:null,time:Date.now()});save();});
 }
 send(data,...args){const m=JSON.parse(data);transport.push({connection:this.qaId,event:'send',type:m.type,request_id:m.request_id,time:Date.now()});save();return super.send(data,...args);}
}
async function connect(){client?.dispose();await sleep(250);client=new LifecycleClient({endpoint:`wss://${cfg.authority}/xr-control`,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter});record('hello',await client.connect());await sleep(120);}
async function local(name){phase=name;const id=++action;fs.writeFileSync(out+`/action_${id}.json`,JSON.stringify({action:name}));for(let i=0;i<1000;i++){const p=out+`/action_${id}_result.json`;if(fs.existsSync(p)){const r=JSON.parse(fs.readFileSync(p));assert.equal(r.pass,true,JSON.stringify(r));record(name,r);return r;}await sleep(20);}throw new Error('native_timeout');}
async function blockedRequest(kind,nativeCheck){
 phase=`post_latch_${kind}`;await connect();const status=await client.status();record('latched_status',status);assert.equal(status.status.connected,true);assert.equal(status.status.startAllowed,false);assert.equal(status.status.resetAllowed,false);assert.equal(status.status.reason,'not_ready');
 const sock=client.socket;assert.equal(sock.readyState,1);assert.ok(client.sessionId);const before=transport.length;let error=null,result=null;
 try{result=await(kind==='select'?client.select('demo'):client.start());}catch(e){error=e.message;}
 assert.equal(result,null);assert.ok(['audit_failed','unavailable'].includes(error),`Unexpected rejection ${error}`);
 const sent=transport.slice(before).find(x=>x.connection===sock.qaId&&x.event==='send'&&x.type===kind);assert.ok(sent,'request must actually be sent on fresh enrolled connection');
 if(error==='unavailable'){
  for(let i=0;i<100&&!sock.qaClose;i++)await sleep(10);
  assert.ok(sock.qaClose,'unavailable must be accompanied by actual remote transport closure');assert.equal(client.view.connected,false);assert.ok(sock.qaClose.code>=1000&&sock.qaClose.code<=4999);
 }else{assert.ok(transport.slice(before).some(x=>x.event==='message'&&x.request_id===sent.request_id&&x.type==='error'&&x.code==='audit_failed'));}
 record('blocked_request',{kind,error,connection:sock.qaId,request_id:sent.request_id,close:sock.qaClose});await local(nativeCheck);
}
try{
 await connect();await client.status();await client.select('demo');await local('prepare');await client.status();phase='START';const receipt=await client.start();record('fault_receipt',receipt);
 assert.equal(receipt.command,'START');assert.equal(receipt.accepted,post);assert.equal(receipt.resulting_state,post?'RUNNING':'READY');assert.equal(receipt.audit,'failed');assert.equal(receipt.reason,'audit_failed');assert.equal(receipt.status.startAllowed,false);assert.equal(receipt.status.resetAllowed,false);assert.equal(client.view.connected,false);
 await local('fault_truth');await blockedRequest('select','latch_unchanged');await blockedRequest('START','latch_unchanged');
 await local('stage_replace');await blockedRequest('select','replacement_unchanged');await blockedRequest('START','replacement_unchanged');record('PASS',true);
}catch(e){record('FAIL',{phase,message:e.message,stack:e.stack});process.exitCode=1;}finally{client?.dispose();}
