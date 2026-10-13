import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {InterfaceClient} from '../../../../../clients/xr_participant/client.js';
const require=createRequire(import.meta.url);const {ws:WebSocket}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const config=JSON.parse(fs.readFileSync(process.env.TASK32_CONTROL_CONFIG,'utf8')),out=process.env.TASK32_QA_OUT;
const result={runtime:process.version,tlsVerification:true,browserOrHeadset:false,checks:[],wire:[]};let client,actionId=0;
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function save(){fs.writeFileSync(out+'/client.json',JSON.stringify(result,null,2));}
function check(name,value){assert.ok(value,name);result.checks.push(name);save();}
class Adapter extends WebSocket{constructor(url,protocol){assert.equal(protocol,'llmpda.xr.control.v4');super(url,protocol,{origin:config.origins[0],perMessageDeflate:false});this.on('message',data=>{const m=JSON.parse(data.toString());result.wire.push(m);save();});}}
async function connect(){client?.dispose();client=new InterfaceClient({endpoint:`wss://${config.authority}/xr-control`,clientId:config.client_id,grant:config.grant,WebSocketClass:Adapter});const hello=await client.connect();check('v4_hello',hello.version===4);await client.refresh();}
async function local(action,extra={}){const id=++actionId;fs.writeFileSync(out+`/action_${id}.json`,JSON.stringify({action,...extra}));const deadline=Date.now()+125000;while(Date.now()<deadline){const path=out+`/action_${id}_result.json`;if(fs.existsSync(path)){const row=JSON.parse(fs.readFileSync(path));assert.ok(row.pass,JSON.stringify(row));return row.result;}await sleep(30);}throw new Error('native_action_timeout');}
async function mutate(command,id=null){await sleep(120);const receipt=await client.mutate(command,id);if(command!=='select')check(command+'_durable',receipt.command===command&&receipt.accepted&&receipt.audit==='durable');return receipt;}
async function prepare(id){await mutate('select',id);await client.refresh();check('explicit_prepare_'+id,client.status.prepareAllowed&&!client.status.startAllowed);await mutate('PREPARE');const deadline=Date.now()+15000;do{await client.refresh();if(client.status.ready&&client.status.startAllowed)break;await sleep(100);}while(Date.now()<deadline);check('authoritative_ready_'+id,client.status.ready&&client.status.startAllowed);await local('prepared',{case:id});}
try{
 await connect();check('empty_no_preseed',!client.status.scenarioLoaded&&client.status.selected_id===null);
 for(const id of ['visual','control']){
  await prepare(id);await mutate('START');await local('baseline');await client.refresh();check('completed_projection_'+id,client.status.completed&&!client.status.running&&!client.status.startAllowed&&client.status.resetAllowed);
  await mutate('RESET');await local('reset');await connect();check('reset_no_selection',client.status.selected_id===null&&!client.status.ready);
 }
 await prepare('control');await mutate('START');await local('running');await mutate('ABORT');await local('abort');await connect();check('abort_projection',client.status.aborted&&!client.status.running);await local('desktop_reset');
 result.pass=true;
}catch(error){result.pass=false;result.error={message:error.message,stack:error.stack};process.exitCode=1;}finally{client?.dispose();save();}
