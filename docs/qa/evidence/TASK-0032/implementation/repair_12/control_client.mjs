import fs from 'node:fs';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {InterfaceClient} from '../../../../../../clients/xr_participant/client.js';
import {safeStatus} from '../../../../../../clients/xr_gateway/protocol.js';

const codes=new Set(['invalid','unauthorized','unavailable','expired','replay','busy','limit','stale','not_ready','rejected','internal','unknown_selection','invalid_state','load_failed','cancelled','audit_unavailable','audit_failed']);
const reasons=new Set(['none','unavailable','no_selection','invalid_state','not_prepared','stale','not_ready','unauthorized']);
const closes=new Set([1000,1001,1002,1003,1005,1006,1007,1008,1009,1010,1011,1012,1013,1014,1015]);
export function closeCode(value){return closes.has(value)?value:'OTHER';}
export function projection(status){
  if(status===undefined)return null;
  safeStatus(status,4);
  if(!reasons.has(status.reason))throw new Error('invalid');
  return {reason:status.reason,connected:status.connected,ready:status.ready,scenarioLoaded:status.scenarioLoaded};
}
export async function acquire(client,clock=()=>performance.now()){
  const rows=[];
  try{
    for(const phase of ['hello','status','catalog']){
      const start=clock();
      try{
        const value=phase==='hello'?await client.connect():phase==='status'?await client.refresh({renew:false}):await client.request('catalog',{cursor:0});
        const entryCount=phase==='catalog'?value.entries.length:null;
        if(entryCount!==null&&(!Number.isInteger(entryCount)||entryCount<0||entryCount>2))throw new Error('invalid');
        rows.push({phase,outcome:'result',code:null,version:4,connected:!!client.sessionId,
          catalog_present:phase==='catalog',entry_count:entryCount,status:phase==='catalog'?null:projection(value.status),
          elapsed_ms:Math.min(15000,Math.max(0,Math.round(clock()-start)))});
      }catch(error){
        rows.push({phase,outcome:'error',code:codes.has(error?.message)?error.message:'OTHER',version:4,
          connected:!!client.sessionId,catalog_present:false,entry_count:null,status:null,
          elapsed_ms:Math.min(15000,Math.max(0,Math.round(clock()-start)))});
        break;
      }
    }
  }finally{client.dispose();}
  return rows;
}
async function main(){
  const config=JSON.parse(fs.readFileSync(process.env.TASK32_CONTROL_CONFIG,'utf8'));
  const {ws:WebSocket}=createRequire(import.meta.url)('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js');
  let close=null;
  class Adapter extends WebSocket{
    constructor(url,protocol){
      if(protocol!=='llmpda.xr.control.v4')throw new Error('invalid');
      super(url,protocol,{origin:config.origins[0],perMessageDeflate:false,rejectUnauthorized:true});
      this.on('close',code=>{close=closeCode(code);});
    }
  }
  const client=new InterfaceClient({endpoint:'wss://'+config.authority+'/xr-control',clientId:config.client_id,grant:config.grant,WebSocketClass:Adapter});
  config.grant='';
  const rows=await acquire(client);
  await new Promise(resolve=>setTimeout(resolve,100));
  const result=JSON.stringify({rows,close_code:close,passed:rows.length===3&&rows.every(x=>x.outcome==='result')});
  if(Buffer.byteLength(result)>4096)throw new Error('invalid');
  fs.writeFileSync(process.env.TASK32_CONTROL_RESULT,result,{flag:'wx'});
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  main().catch(()=>{process.exitCode=1;});
}
