import {WssTransport} from './wss_transport.js';

export function disconnectedView() {
  return Object.freeze({connected:false,scenarioLoaded:false,ready:false,running:false,
    completed:false,aborted:false,startAllowed:false,resetAllowed:false,selected_id:null,reason:'unavailable'});
}

// A small frontend adapter, not a trial state machine. Every live flag is supplied
// by a correlated v2 host response; loss of its socket immediately clears them.
export class ParticipantClient extends WssTransport {
  constructor(options) {
    if (Object.hasOwn(options,'protocolVersion') && options.protocolVersion !== 2) throw new Error('invalid');
    super({...options,protocolVersion:2});
    this.view = disconnectedView();
    this.onStatus = options.onStatus ?? (() => {});
  }

  _disconnected() {
    this.view = disconnectedView();
    this._notify();
  }

  _notify() {
    // Consumer rendering failures cannot interfere with transport cleanup or receipts.
    try { this.onStatus?.(this.view); } catch { /* The host observation remains authoritative. */ }
  }

  _received(message) {
    if (message.payload.status) this.view = Object.freeze({...message.payload.status});
    else if (message.payload.commands) this.view = Object.freeze({...disconnectedView(),connected:true});
    else return;
    this._notify();
  }

  status() { return this.request('status'); }
  catalog(cursor = 0) { return this.request('catalog',{cursor}); }
  select(selectionId) { return this.request('select',{selection_id:selectionId,host_revision:this.hostRevision}); }
  start() { return this.request('START',{host_revision:this.hostRevision}); }
  reset() { return this.request('RESET',{host_revision:this.hostRevision}); }
  abort() { return this.request('ABORT',{host_revision:this.hostRevision}); }
}
