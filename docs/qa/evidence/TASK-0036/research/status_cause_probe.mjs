// Read-only production imports; no sockets, browser, native runtime, or trial calls.
import {ParticipantApp} from '../../../../../clients/xr_participant/app.js';
const status={connected:true,running:false,ready:true};
const client={status,hostRevision:1,sessionId:'synthetic',uncertain:false};
const view={session:{},streaming:true,media:{state:'Connected'}};
const app=new ParticipantApp({client,view,interaction:{cancel(){},source(){return {look:'head',hand:'hand'};}}});
const rows=[];
function sample(event){rows.push({event,controlConnected:client.status.connected,mediaState:view.media.state,streaming:view.streaming,title:app.content().title});}
sample('healthy');
client.status={...status,connected:false};client.onStatus();sample('control_lost_media_alive');
client.status={...status,connected:true};client.onStatus();sample('control_recovers_feedback_latched');
console.log(JSON.stringify({scope:'deterministic local projection only; incident trigger not established',rows},null,2));
