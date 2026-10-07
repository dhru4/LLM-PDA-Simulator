import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {LifecycleClient} from '../../../../../clients/xr_gateway/lifecycle_client.js';
const require=createRequire(import.meta.url),{ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8')),out=process.env.TASK31_QA_OUT,rows=[];let client,action=0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));function record(name,value){rows.push({name,value});fs.writeFileSync(out+'/client.json',JSON.stringify({runtime:process.version,verifiedTLS:true,browserOrHeadset:false,rows},null,2));}
class Adapter extends WS{constructor(u,p){assert.equal(p,'llmpda.xr.control.v3');super(u,p,{origin:cfg.origins[0],perMessageDeflate:false});}}
async function local(name){const id=++action;fs.writeFileSync(out+`/action_${id}.json`,JSON.stringify({action:name}));for(let n=0;n<500;n++){const path=out+`/action_${id}_result.json`;if(fs.existsSync(path)){const r=JSON.parse(fs.readFileSync(path));assert.equal(r.pass,true);record(name,r);return;}await sleep(20);}throw new Error('native_timeout');}
async function connect(){client?.dispose();await sleep(150);client=new LifecycleClient({endpoint:`wss://${cfg.authority}/xr-control`,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter});record('hello',await client.connect());await client.status();}
try{
 for(const ending of ['RESET','ABORT']){await connect();record('select',await client.select('demo'));await local('prepare');await client.status();const start=await client.start();record('START',start);assert.equal(start.command,'START');assert.equal(start.accepted,true);assert.equal(start.audit,'durable');assert.equal(start.resulting_state,'RUNNING');await local('running');await client.status();const result=await(ending==='RESET'?client.reset():client.abort());record(ending,result);assert.equal(result.command,ending);assert.equal(result.accepted,true);assert.equal(result.audit,'durable');assert.equal(result.resulting_state,ending==='RESET'?'READY':'ABORTED');await local(ending.toLowerCase());}
 record('PASS',true);
}catch(e){record('FAIL',{message:e.message,stack:e.stack});process.exitCode=1;}finally{client?.dispose();}
