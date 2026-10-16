import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {WssTransport} from '../../../../../clients/xr_gateway/wss_transport.js';
const require=createRequire(import.meta.url);
const {ws:WebSocket}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const config=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8'));
const out=process.env.TASK29_QA_OUT;
class Adapter extends WebSocket {constructor(url,protocol){super(url,protocol,{origin:config.origins[0],perMessageDeflate:false});}}
const client=new WssTransport({endpoint:`wss://${config.authority}/xr-control`,clientId:config.client_id,grant:config.grant,WebSocketClass:Adapter});
const rows=[];let id=0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function record(name,value){rows.push({name,value,time:Date.now()});fs.writeFileSync(out+'/client.json',JSON.stringify({runtime:process.version,tlsVerification:true,browserOrHeadset:false,rows},null,2));}
async function req(type,payload={}) {await sleep(110);const value=await client.request(type,payload);record(type,value);return value;}
async function denied(type,payload,code){await sleep(110);await assert.rejects(client.request(type,payload),e=>e.message===code);record('denied_'+type,code);}
async function local(action){const serial=++id;fs.writeFileSync(out+`/action_${serial}.json`,JSON.stringify({action}));for(let n=0;n<900;n++){const file=out+`/action_${serial}_result.json`;if(fs.existsSync(file)){const result=JSON.parse(fs.readFileSync(file));assert.equal(result.pass,true,JSON.stringify(result));record('local_'+action,result);return result;}if(action==='run_baseline' && n>0 && n%50===0)await req('status');await sleep(100);}throw new Error('native_action_timeout');}
async function connect(){record('hello',await client.connect());await sleep(150);}
async function select(id){const status=await req('status');return req('select',{selection_id:id,host_revision:status.host_revision});}
async function start(){const s=await req('status');assert.equal(s.ready,true);const r=await req('START',{host_revision:s.host_revision});assert.equal(r.state,'RUNNING');}
try {
 await connect();assert.equal((await req('status')).state,'EMPTY');
 const catalog=await req('catalog',{cursor:0});assert.deepEqual(catalog.entries.map(x=>x.id),['demo','visual']);assert.equal(catalog.next_cursor,2);assert.deepEqual((await req('catalog',{cursor:2})).entries.map(x=>x.id),['control']);
 await denied('select',{selection_id:'unknown',host_revision:client.hostRevision},'rejected');
 const chosen=await select('demo');assert.equal(chosen.state,'ARMED');assert.equal(chosen.ready,false);
 await denied('START',{host_revision:client.hostRevision},'not_ready');
 const stale=client.hostRevision;await local('prepare');
 await denied('START',{host_revision:stale},'stale');await start();await local('observe_running');
 const running=await req('status');await denied('select',{selection_id:'visual',host_revision:running.host_revision},'rejected');
 const reset=await req('RESET',{host_revision:client.hostRevision});assert.equal(reset.state,'ARMED');assert.equal(client.sessionId,null);await local('check_reset');
 await sleep(400);await connect();await select('visual');await local('prepare');await start();
 await local('run_baseline');
 const done=await req('status');await req('RESET',{host_revision:done.host_revision});await local('check_reset');
 await sleep(400);await connect();await select('control');await local('prepare');await start();await local('run_baseline');
 const controlDone=await req('status');await req('RESET',{host_revision:controlDone.host_revision});await local('check_reset');
 await sleep(400);await connect();await select('demo');await local('prepare');await start();await local('observe_running');
 const abort=await req('ABORT',{host_revision:client.hostRevision});assert.equal(abort.state,'ABORTED');assert.equal(client.sessionId,null);await local('check_abort');
 record('PASS',true);
} catch(error){record('FAIL',{message:error.message,stack:error.stack});process.exitCode=1;} finally {client.dispose();}
