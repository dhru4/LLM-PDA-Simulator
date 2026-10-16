import fs from 'node:fs';
import {createRequire} from 'node:module';
import {WssTransport} from '../../../../../clients/xr_gateway/wss_transport.js';
const require=createRequire(import.meta.url);
const {ws:WebSocket}=require('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
const config=JSON.parse(fs.readFileSync(process.env.LLMPDA_XR_GATEWAY_CONFIG,'utf8'));
class Adapter extends WebSocket {constructor(url,protocol){super(url,protocol,{origin:config.origins[0],perMessageDeflate:false});}}
const client=new WssTransport({endpoint:`wss://${config.authority}/xr-control`,clientId:config.client_id,grant:config.grant,WebSocketClass:Adapter});
const result={runtime:process.version,tlsVerification:true,adapter:'playwright-core ws diagnostic adapter; exact Origin; no compression',browserOrHeadset:false};
try {result.hello=await client.connect();result.status=await client.request('status');if(result.status.state==='UNAVAILABLE')throw new Error('native host unavailable');result.pass=true;} catch(error){result.pass=false;result.error=error.message;process.exitCode=1;} finally {client.dispose();fs.writeFileSync(process.env.TASK29_QA_OUT+'/client.json',JSON.stringify(result,null,2));}
