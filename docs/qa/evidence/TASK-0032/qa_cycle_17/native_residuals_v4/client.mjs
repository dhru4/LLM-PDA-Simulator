import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {WssTransport} from '../../../../../../clients/xr_gateway/wss_transport.js';
import {ParticipantClient} from '../../../../../../clients/xr_gateway/participant_client.js';
import {LifecycleClient} from '../../../../../../clients/xr_gateway/lifecycle_client.js';
import {InterfaceClient} from '../../../../../../clients/xr_participant/client.js';
import {safeStatus} from '../../../../../../clients/xr_gateway/protocol.js';
import {publish} from './publication.mjs';
import {assertCompatibilityStatus} from './compatibility_contract.mjs';
const require=createRequire(import.meta.url),{ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8')),version=cfg.protocol_version,out=process.env.TASK32_RESIDUAL_OUT,mode=process.argv[2];
const result={version,mode,verifiedTLS:true,browser:false,checks:[],responses:[]};let client,id=0;
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function save(){fs.writeFileSync(out+`/client_${mode}_v${version}.json`,JSON.stringify(result,null,2));}
function check(name,value){assert.ok(value,name);result.checks.push(name);save();}
class Adapter extends WS {constructor(url,protocol){assert.equal(protocol,`llmpda.xr.control.v${version}`);super(url,protocol,{origin:cfg.origins[0],perMessageDeflate:false});}}
async function connect(){client?.dispose();const options={endpoint:`wss://${cfg.authority}/xr-control`,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter};client=version===1?new WssTransport(options):version===2?new ParticipantClient(options):version===3?new LifecycleClient(options):new InterfaceClient(options);const hello=await client.connect();check('hello_version',hello.version===version);}
async function request(command,payload={}){await sleep(150);const response=await client.request(command,payload);result.responses.push({command,response});save();return response;}
async function status(){const r=await request('status');if(version<3)assertCompatibilityStatus(version,r);else{assert.equal(r.outcome,'status');safeStatus(r.status,version);assert.deepEqual(Object.keys(r).sort(),['outcome','host_revision','status'].sort());}return r;}
async function mutation(command,selection){await status();return request(command,{host_revision:client.hostRevision,...(command==='select'?{selection_id:selection}:{})});}
async function denied(command,selection,code){try{await mutation(command,selection);assert.fail('expected '+code);}catch(e){assert.equal(e.message,code);check(command+'_'+code,true);}}
async function local(action){const key=`${mode}_${++id}`;publish(out+`/action_${key}.json`,{action});const end=Date.now()+25000;while(Date.now()<end){const p=out+`/action_${key}_result.json`;if(fs.existsSync(p)){const value=JSON.parse(fs.readFileSync(p));assert.ok(value.pass,JSON.stringify(value));return value;}await sleep(25);}throw new Error('native_action_timeout');}
try{
 await connect();await status();
 if(mode==='compat'){
  if(version<=2){try{await mutation('START');assert.fail('expected not_ready');}catch(e){assert.equal(e.message,'not_ready');check('safe_start_rejection',true);}}
  else{const r=await mutation('START');check('safe_start_receipt',r.command==='START'&&r.accepted===false&&r.reason==='not_ready'&&r.audit==='durable');}
 }else{
  assert.equal(version,4);await local('baseline');await denied('select','missing','unknown_selection');await local('unchanged');
  await denied('select','invalid','load_failed');await local('invalid_bundle_no_execution');
  await mutation('select','control');await local('selected');await mutation('select','control');await local('reselected');
  const before=await mutation('START');check('unprepared_start_safe',!before.accepted&&before.reason==='not_ready'&&before.audit==='durable');await local('not_running');
  const prepare=await mutation('PREPARE');check('prepare_durable',prepare.accepted&&prepare.audit==='durable');
  const end=Date.now()+15000;let view;do{view=(await status()).status;if(view.ready&&view.startAllowed)break;await sleep(100);}while(Date.now()<end);
  check('prepared_authoritative',view.ready&&view.startAllowed);await local('prepared');
  await local('desktop_start');await connect();const running=await status();check('actual_running_projection',running.status.running&&!running.status.prepareAllowed);await denied('select','control','invalid_state');await local('running_unchanged');
  await local('desktop_reset_three_updates');await connect();const reset=await status();check('reset_projection',!reset.status.running&&!reset.status.ready&&reset.status.selected_id===null);await local('no_overwrite');
 }
 result.pass=true;
}catch(e){result.pass=false;result.error={name:e.name,message:e.message,stack:e.stack};process.exitCode=1;}finally{client?.dispose();save();}

