import {WssTransport} from './wss_transport.js';
import {disconnectedView} from './participant_client.js';

// Structured rejections resolve as receipts. No retry or inferred world state.
export class LifecycleClient extends WssTransport {
  constructor(options) {
    if (Object.hasOwn(options,'protocolVersion') && options.protocolVersion!==3) throw new Error('invalid');
    super({...options,protocolVersion:3});
    this.view=disconnectedView();
    this.onStatus=options.onStatus??(()=>{});
  }
  _notify() {try {this.onStatus?.(this.view);} catch {/* Consumer rendering cannot strand transport cleanup. */}}
  _disconnected() {this.view=disconnectedView();this._notify();}
  _received(message) {
    if (message.payload.status) this.view=Object.freeze({...message.payload.status});
    else if (message.payload.commands) this.view=Object.freeze({...disconnectedView(),connected:true});
    else return;
    this._notify();
  }
  status() {return this.request('status');}
  catalog(cursor=0) {return this.request('catalog',{cursor});}
  select(selectionId) {return this.request('select',{selection_id:selectionId,host_revision:this.hostRevision});}
  start() {return this.request('START',{host_revision:this.hostRevision});}
  reset() {return this.request('RESET',{host_revision:this.hostRevision});}
  abort() {return this.request('ABORT',{host_revision:this.hostRevision});}
}
