import fs from 'node:fs';
import assert from 'node:assert/strict';
import {InterfaceClient} from '../../../../../../clients/xr_participant/client.js';
import {ParticipantApp} from '../../../../../../clients/xr_participant/app.js';
import {COPY} from '../../../../../../clients/xr_participant/copy.js';
const fixtures=JSON.parse(fs.readFileSync(new URL('./synthetic-control-fixtures.json',import.meta.url),'utf8'));
const rows=[];
for(const fixture of fixtures){
 let sequence=0,index=0;
 class Socket{
  constructor(){this.readyState=0;queueMicrotask(()=>{this.readyState=1;this.onopen?.();});}
  send(raw){const request=JSON.parse(raw),response=fixture.responses[index++];assert.equal(request.type,response.request);
   queueMicrotask(()=>this.onmessage?.({data:JSON.stringify({version:4,type:response.type,client_id:request.client_id,
    session_id:'a'.repeat(32),request_id:request.request_id,sequence:++sequence,payload:response.payload})}));}
  close(){this.readyState=3;}
 }
 const client=new InterfaceClient({endpoint:'wss://localhost:9443/xr-control',clientId:'xr-client',grant:'G'.repeat(43),WebSocketClass:Socket});
 const app=new ParticipantApp({client,interaction:{cancel(){},source(){return {look:'lost',hand:'lost'};}},view:{session:null,streaming:false,async leave(){}},setTimer:()=>1,clearTimer:()=>{}});
 await app.connect();
 rows.push({case:fixture.name,session_retained:client.sessionId!==null,entries:app.entries.length,
  simulator_unavailable_feedback:app.feedback===COPY.simulator_unavailable,last_request:fixture.responses[index-1].request});
 assert.equal(rows.at(-1).session_retained,true);
 assert.equal(rows.at(-1).simulator_unavailable_feedback,fixture.name!=='normal');
 await app.dispose();
}
fs.writeFileSync(new URL('./offline-client-result.json',import.meta.url),JSON.stringify({synthetic_only:true,no_network:true,rows},null,2)+'\n');
console.log(JSON.stringify(rows));
