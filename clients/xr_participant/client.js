import {WssTransport} from '../xr_gateway/wss_transport.js';
import {safeStatus} from '../xr_gateway/protocol.js';

const knownRejections=new Set(['unauthorized','stale','not_ready','invalid_state','unknown_selection','load_failed','rejected']);
export class InterfaceClient extends WssTransport {
  constructor(options) {
    super({...options,protocolVersion:4});
    this.status=null;this.uncertain=false;this.mutationPending=false;this.readPending=null;this.onStatus=null;
  }
  _notify() {try{this.onStatus?.(this.status);}catch{}}
  _received(message) {
    if(message.payload.audit==='failed')this.uncertain=true;
    if(message.payload.status){safeStatus(message.payload.status,4);this.status=Object.freeze({...message.payload.status});this._notify();}
  }
  _disconnected() {
    if(this.status)this.status=Object.freeze({...this.status,connected:false,startAllowed:false,resetAllowed:false,prepareAllowed:false});
    this._notify();
  }
  async refresh({renew=true}={}) {
    if(this.readPending)return this.readPending;
    const read=async()=>{
      if(!this.sessionId)throw new Error('unavailable');
      if(renew&&this.sequence>=240)await this.connect();
      return this.request('status');
    };
    this.readPending=read();
    try{return await this.readPending;}finally{this.readPending=null;}
  }
  async catalog(cursor=0){await this.refresh();return this.request('catalog',{cursor});}
  async mutate(command,selectionId=null,expectedRevision=null) {
    if(this.uncertain||this.mutationPending)throw new Error('unknown');
    this.mutationPending=true;let sent=false;
    try {
      await this.refresh();
      if(expectedRevision!==null&&this.hostRevision!==expectedRevision)throw new Error('stale');
      if(!this.commands.includes(command))throw new Error('unauthorized');
      const view=this.status;
      if(!view?.connected)throw new Error('unavailable');
      const flag={PREPARE:'prepareAllowed',START:'startAllowed',RESET:'resetAllowed'}[command];
      if(flag&&!view[flag])throw new Error('not_ready');
      if(command==='select'&&(view.running||view.preparing))throw new Error('invalid_state');
      const payload={host_revision:this.hostRevision};
      if(command==='select')payload.selection_id=selectionId;
      sent=true;
      const result=await this.request(command,payload);
      if(result.audit==='failed')this.uncertain=true;
      return result;
    } catch(error) {
      if(sent&&!knownRejections.has(error.message))this.uncertain=true;
      throw error;
    } finally {this.mutationPending=false;}
  }
}
