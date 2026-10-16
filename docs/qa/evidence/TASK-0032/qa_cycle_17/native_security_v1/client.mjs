// N2A: verified TLS, one malformed outer event, stage retirement and managed reconnects.
import fs from 'node:fs';import assert from 'node:assert/strict';import {randomBytes} from 'node:crypto';import {createRequire} from 'node:module';
import {InterfaceClient} from '../../../../../../clients/xr_participant/client.js';
import {envelope,validate} from '../../../../../../clients/xr_gateway/protocol.js';
import {publish} from './publication.mjs';
const require=createRequire(import.meta.url),{ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8')),out=process.env.TASK32_RESIDUAL_OUT;
const result={scope:'N2A',verifiedTLS:true,browser:false,trial_count:0,checks:[],closures:[]};let client,raw,id=0;
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function save(){publish(out+'/client_result.json',result);}
function check(name,value){assert.ok(value,name);result.checks.push({name,utc_ms:Date.now()});save();}
class Adapter extends WS{constructor(url,protocol){assert.equal(protocol,'llmpda.xr.control.v4');super(url,protocol,{origin:cfg.origins[0],perMessageDeflate:false});}}
async function bounded(p,label,ms=5000){let timer;try{return await Promise.race([p,new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error(label+'_timeout')),ms);})]);}finally{clearTimeout(timer);}}
function event(socket,name){return new Promise((resolve,reject)=>{const ok=(...args)=>{clean();resolve(args);},bad=()=>{clean();reject(new Error(name+'_socket_error'));},clean=()=>{socket.off(name,ok);socket.off('error',bad);};socket.once(name,ok);socket.once('error',bad);});}
async function local(action){publish(out+`/action_${++id}.json`,{action});const end=Date.now()+25000;while(Date.now()<end){const path=out+`/action_${id}_result.json`;if(fs.existsSync(path)){const value=JSON.parse(fs.readFileSync(path));assert.equal(value.pass,true,'native_'+action);return value.result;}await sleep(25);}throw new Error('native_action_timeout');}
async function connect(label){await sleep(250);client?.dispose();client=new InterfaceClient({endpoint:`wss://${cfg.authority}/xr-control`,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter});const hello=await client.connect();check(label+'_hello',hello.version===4);const value=await client.refresh();check(label+'_empty_status',value.outcome==='status'&&value.status.connected&&!value.status.running&&!value.status.scenarioLoaded&&!value.status.ready);}
try{
 await local('sentinel_begin');
 raw=new Adapter(`wss://${cfg.authority}/xr-control`,'llmpda.xr.control.v4');await bounded(event(raw,'open'),'raw_open');
 const helloReply=event(raw,'message');raw.send(envelope('hello',cfg.client_id,null,randomBytes(16).toString('hex'),1,{grant:cfg.grant,client_nonce:randomBytes(16).toString('hex')},4));
 const hello=validate(String((await bounded(helloReply,'raw_hello'))[0]),true,4);check('raw_authenticated_hello',hello.type==='result'&&hello.payload.version===4);
 const closed=event(raw,'close');raw.send(JSON.stringify({type:'task32.qa.forbidden',payload:{source:'network_negative_control'}}));
 const [code]=await bounded(closed,'forbidden_closed');result.closures.push({boundary:'forbidden_outer_event',code,utc_ms:Date.now()});check('forbidden_connection_closed',raw.readyState===WS.CLOSED);
 await local('sentinel_finish');
 await connect('before_stage_close');const stageClosed=event(client.socket,'close');await local('stage_close');const [stageCode]=await bounded(stageClosed,'stage_closed');result.closures.push({boundary:'stage_retirement',code:stageCode,utc_ms:Date.now()});check('stage_socket_retired',client.sessionId===null);client.dispose();
 await local('stage_reopen');await connect('replacement');
 for(let cycle=1;cycle<=3;cycle++){
  const wasSession=client.sessionId,managedClosed=event(client.socket,'close');const reply=await local('cycle');const [managedCode]=await bounded(managedClosed,'managed_close');result.closures.push({boundary:'managed_'+cycle,code:managedCode,utc_ms:Date.now()});check('managed_'+cycle+'_retired',reply.cycle===cycle&&client.sessionId===null);client.dispose();await connect('managed_'+cycle);check('managed_'+cycle+'_new_session',client.sessionId!==wasSession);
 }
 client.dispose();await sleep(250);await local('final');result.pass=true;
}catch(error){result.pass=false;result.error={name:error.name,message:error.message,stack:error.stack};process.exitCode=1;}finally{client?.dispose();if(raw&&raw.readyState!==WS.CLOSED)raw.terminate();save();}
