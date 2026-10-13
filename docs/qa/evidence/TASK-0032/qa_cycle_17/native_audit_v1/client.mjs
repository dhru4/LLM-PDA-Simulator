// Explicit QA request driver; real production client and verified TLS, no raw-frame logging.
import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {InterfaceClient} from '../../../../../../clients/xr_participant/client.js';
import {validate} from '../../../../../../clients/xr_gateway/protocol.js';
import {publish} from './publication.mjs';
const require=createRequire(import.meta.url),{ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8')),out=process.env.TASK32_RESIDUAL_OUT,post=process.env.TASK32_AUDIT_MODE==='post';
const result={scope:'N2B',mode:post?'post':'pre',verifiedTLS:true,browser:false,trials:0,checks:[],transport:[],receipts:[]};let client,action=0,connection=0;
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function save(){publish(out+'/client_result.json',result);}
function check(name,ok){assert.ok(ok,name);result.checks.push({name,utc_ms:Date.now()});save();}
class Adapter extends WS{
 constructor(url,protocol){assert.equal(protocol,'llmpda.xr.control.v4');super(url,protocol,{origin:cfg.origins[0],perMessageDeflate:false});this.qaId=++connection;this.qaClose=null;
  this.on('message',bytes=>{const raw=String(bytes);assert.ok(!raw.includes(cfg.grant)&&!raw.includes('QA_OPERATING')&&!raw.includes(cfg.catalog[0].context.participant_id));const m=validate(raw,true,4);result.transport.push({connection:this.qaId,event:'message',type:m.type,request_id:m.request_id,code:m.payload.code??null,command:m.payload.command??null,utc_ms:Date.now()});save();});
  this.on('close',code=>{this.qaClose={connection:this.qaId,event:'close',code,utc_ms:Date.now()};result.transport.push(this.qaClose);save();});
  this.on('error',e=>{result.transport.push({connection:this.qaId,event:'error',name:e.name,utc_ms:Date.now()});save();});
 }
 send(data,...args){const m=JSON.parse(data);result.transport.push({connection:this.qaId,event:'send',type:m.type,request_id:m.request_id,utc_ms:Date.now()});save();return super.send(data,...args);}
}
async function connect(){client?.dispose();await sleep(250);client=new InterfaceClient({endpoint:`wss://${cfg.authority}/xr-control`,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter});check('hello_v4', (await client.connect()).version===4);await sleep(120);return client.refresh();}
async function local(name){publish(out+`/action_${++action}.json`,{action:name});const end=Date.now()+25000;while(Date.now()<end){const path=out+`/action_${action}_result.json`;if(fs.existsSync(path)){const reply=JSON.parse(fs.readFileSync(path));assert.equal(reply.pass,true,'native_'+name);return reply.result;}await sleep(25);}throw new Error('native_action_timeout');}
async function blocked(command,actionName){
 const view=(await connect()).status;check('latched_safe_status_'+command,view.connected&&!view.startAllowed&&!view.resetAllowed&&!view.prepareAllowed&&view.reason==='not_ready');
 const socket=client.socket;assert.equal(socket.readyState,1);const begin=result.transport.length;let error=null,response=null;
 try{response=await client.request(command,{host_revision:client.hostRevision,...(command==='select'?{selection_id:'control'}:{})});}catch(e){error=e.message;}
 const sent=result.transport.slice(begin).find(x=>x.connection===socket.qaId&&x.event==='send'&&x.type===command);check('actual_remote_request_'+command,!!sent);check('no_post_latch_success_'+command,response===null&&['audit_failed','unavailable'].includes(error));
 if(error==='audit_failed')check('correlated_host_rejection_'+command,result.transport.slice(begin).some(x=>x.event==='message'&&x.request_id===sent.request_id&&x.type==='error'&&x.code==='audit_failed'));
 else{for(let i=0;i<100&&!socket.qaClose;i++)await sleep(10);check('actual_host_connection_closed_'+command,!!socket.qaClose&&client.sessionId===null);}
 await local(actionName);
}
try{
 await connect();const selected=await client.mutate('select','control');check('selected',selected.outcome==='selected');await local('selected');
 const receipt=await client.mutate('PREPARE');result.receipts.push(receipt);check('truthful_prepare_receipt',receipt.command==='PREPARE'&&receipt.accepted===post&&receipt.audit==='failed'&&receipt.reason==='audit_failed'&&!receipt.status.startAllowed&&!receipt.status.resetAllowed&&!receipt.status.prepareAllowed);check('failed_receipt_disconnect',client.sessionId===null);
 await local('fault_truth');await blocked('select','latch_unchanged');await blocked('PREPARE','latch_unchanged');
 if(post){await local('stage_replace');await blocked('select','replacement_unchanged');await blocked('PREPARE','replacement_unchanged');}
 result.pass=true;
}catch(error){result.pass=false;result.error={name:error.name,message:error.message,stack:error.stack};process.exitCode=1;}finally{client?.dispose();save();}
