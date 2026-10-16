import fs from 'node:fs';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
import {WssTransport} from '../../../../../clients/xr_gateway/wss_transport.js';import {ParticipantClient} from '../../../../../clients/xr_gateway/participant_client.js';
import {assertCompatibilityStatus} from './compatibility_contract.mjs';
const require=createRequire(import.meta.url),{ws:WS}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const cfg=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8')),version=cfg.protocol_version,result={version,verifiedTLS:true,runtime:process.version};
class Adapter extends WS{constructor(u,p){assert.equal(p,`llmpda.xr.control.v${version}`);super(u,p,{origin:cfg.origins[0],perMessageDeflate:false});}}
const options={endpoint:`wss://${cfg.authority}/xr-control`,clientId:cfg.client_id,grant:cfg.grant,WebSocketClass:Adapter};const client=version===1?new WssTransport(options):new ParticipantClient(options);
try{result.hello=await client.connect();assert.equal(result.hello.version,version);result.status=await client.request('status');assertCompatibilityStatus(version,result.status);result.pass=true;}catch(e){result.pass=false;result.error=e.message;process.exitCode=1;}finally{client.dispose();fs.writeFileSync(process.env.TASK31_QA_OUT+`/compatibility_v${version}_client.json`,JSON.stringify(result,null,2));}
