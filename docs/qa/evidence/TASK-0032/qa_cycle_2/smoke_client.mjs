import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {InterfaceClient} from '../../../../../clients/xr_participant/client.js';
const require=createRequire(import.meta.url);const {ws:WebSocket}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const config=JSON.parse(fs.readFileSync(process.env.TASK32_CONTROL_CONFIG,'utf8'));
class Adapter extends WebSocket{constructor(url,protocol){assert.equal(protocol,'llmpda.xr.control.v4');super(url,protocol,{origin:config.origins[0],perMessageDeflate:false});}}
const client=new InterfaceClient({endpoint:`wss://${config.authority}/xr-control`,clientId:config.client_id,grant:config.grant,WebSocketClass:Adapter});
const result={runtime:process.version,tlsVerification:true,adapter:'playwright-core1.62.1 ws; exact Origin; no compression',browserOrHeadset:false,checks:[]};
function check(name,value){assert.ok(value,name);result.checks.push(name);}
try{
 const hello=await client.connect();check('v4_hello',hello.version===4);
 await client.refresh();result.initial=client.status;check('initial_empty_unselected',client.status.connected&&client.status.selected_id===null&&!client.status.scenarioLoaded);
 const catalog=await client.catalog();check('approved_catalog',catalog.entries.some(x=>x.id==='control'));
 const selected=await client.mutate('select','control');check('selected',selected.status.selected_id==='control');
 await client.refresh();check('explicit_prepare_required',client.status.prepareAllowed&&!client.status.startAllowed);
 const prepare=await client.mutate('PREPARE');result.prepare=prepare;check('prepare_durable',prepare.command==='PREPARE'&&prepare.accepted&&prepare.audit==='durable');
 const preparationDeadline=Date.now()+15000;result.preparationStatuses=[];
 do{await client.refresh();result.preparationStatuses.push({elapsedMs:15000-(preparationDeadline-Date.now()),status:client.status});if(client.status.ready&&client.status.startAllowed)break;await new Promise(resolve=>setTimeout(resolve,100));}while(Date.now()<preparationDeadline);
 check('prepared_ready',client.status.ready&&client.status.startAllowed);
 const start=await client.mutate('START');result.start=start;check('start_durable',start.command==='START'&&start.accepted&&start.audit==='durable');
 await client.refresh();check('running',client.status.running);
 const reset=await client.mutate('RESET');result.reset=reset;check('reset_durable',reset.command==='RESET'&&reset.accepted&&reset.audit==='durable');
 result.pass=true;
}catch(error){result.pass=false;result.error=error.message;process.exitCode=1;}finally{client.dispose();fs.writeFileSync(process.env.TASK32_QA_OUT+'/client.json',JSON.stringify(result,null,2));}
