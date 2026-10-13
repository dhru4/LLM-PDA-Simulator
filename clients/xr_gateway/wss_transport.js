import { COMMANDS, OUTCOMES, envelope, validate, profile, subprotocol, commandsFor, lifecycleCommandsFor } from './protocol.js';

function nonce() {
  const data = new Uint8Array(16); globalThis.crypto.getRandomValues(data);
  return Array.from(data, x => x.toString(16).padStart(2,'0')).join('');
}

export class WssTransport {
  constructor({endpoint, clientId, grant, WebSocketClass = globalThis.WebSocket, protocolVersion = 1, onControlDiagnostic}) {
    this.protocolVersion = profile(protocolVersion);
    const url = new URL(endpoint);
    if (url.protocol !== 'wss:' || url.pathname !== '/xr-control' || url.search || url.hash || url.username || url.password) throw new Error('invalid');
    // Validate enrollment before retaining its secret in memory.
    envelope('hello',clientId,null,nonce(),1,{grant,client_nonce:nonce()},this.protocolVersion);
    this.endpoint = endpoint; this.clientId = clientId; this.grant = grant;
    this.WebSocketClass = WebSocketClass; this.socket = null; this.generation = 0;
    this.pending = new Map(); this.sessionId = null; this.sequence = 0; this.hostSequence = 0;
    this.commands = []; this.hostRevision = 0;
    this.connectTimer = null; this.connectReject = null;
    this.onControlDiagnostic=this.protocolVersion===4&&typeof onControlDiagnostic==='function'?onControlDiagnostic:null;
    this.controlCount=0;this.controlConnection=null;
  }

  _controlAttempt(phase) {
    try {
      const connection=this.controlConnection;
      if(!connection||connection.generation!==this.generation||!['hello','status','catalog'].includes(phase)||connection.first[phase])return null;
      connection.first[phase]=true;
      return {phase,start:performance.now(),generation:this.generation};
    }catch{return null;}
  }

  _control(operation,event,code=null,payload=null,closeCode=null) {
    try {
      const connection=this.controlConnection;
      if(!this.onControlDiagnostic||!operation||!connection||operation.generation!==this.generation||connection.generation!==this.generation)return;
      const terminal=['socket_error','socket_close'].includes(event);
      if(this.controlCount>=24||connection.count>=(terminal?12:10))return;
      const record={kind:'control',phase:operation.phase,event,code,close_code:closeCode,version:4,
        elapsed_ms:Math.min(15000,Math.max(0,Math.round(performance.now()-operation.start))),connected:!!this.sessionId,
        status_reason:payload?.status?.reason??null,ready:payload?.status?.ready??null,
        catalog_count:operation.phase==='catalog'&&payload?.entries?payload.entries.length:null};
      connection.count++;this.controlCount++;
      this.onControlDiagnostic(record);
    }catch{} // Optional observation never changes control authority or completion.
  }

  _disconnect(code = 'unavailable') {
    this.generation++;
    clearTimeout(this.connectTimer); this.connectTimer = null;
    const rejectConnect = this.connectReject; this.connectReject = null;
    if (rejectConnect) rejectConnect(new Error(code));
    const old = this.socket; this.socket = null; this.sessionId = null; this.commands = [];
    if (old) { old.onopen = old.onmessage = old.onerror = old.onclose = null; old.close(); }
    for (const item of this.pending.values()) { clearTimeout(item.timer); item.reject(new Error(code)); }
    this.pending.clear();
    this._disconnected();
  }

  _disconnected() {}
  _received(_message) {}

  connect() {
    this._disconnect();
    this.controlConnection=null;
    try{if(this.onControlDiagnostic)this.controlConnection={phase:'socket',start:performance.now(),generation:this.generation,count:0,first:{hello:false,status:false,catalog:false}};}catch{}
    if (!this.grant) {this._control(this._controlAttempt('hello'),'local_rejected','unauthorized');return Promise.reject(new Error('unauthorized'));}
    this.sequence = this.hostSequence = 0;
    const generation = this.generation;
    // Standard browser constructor: no custom headers, URL grant or cookies.
    let socket;
    try {socket = new this.WebSocketClass(this.endpoint, subprotocol(this.protocolVersion));}
    catch(error){this._control(this.controlConnection,'local_rejected','OTHER');throw error;}
    this.socket = socket;
    return new Promise((resolve,reject) => {
      this.connectReject = reject;
      const timer = setTimeout(() => { if (generation === this.generation) {this._control(this.controlConnection,'connect_timeout','expired');this._disconnect('expired');} },3000);
      this.connectTimer = timer;
      socket.onopen = () => {
        if (generation !== this.generation) return;
        this._control(this.controlConnection,'open');
        this._send('hello',{grant:this.grant,client_nonce:nonce()}).then(result => {
          clearTimeout(timer);
          if (generation === this.generation) { this.connectTimer = null; this.connectReject = null; }
          resolve(result);
        }, error => {clearTimeout(timer); reject(error);});
      };
      socket.onmessage = event => {
        if (generation !== this.generation) return;
        let diagnostic=null,rejectionReported=false,identified=false;
        try {
          const message = validate(event.data,true,this.protocolVersion);
          const item = this.pending.get(message.request_id);
          if (!item || message.client_id !== this.clientId || message.sequence <= this.hostSequence || (this.sessionId && message.session_id !== this.sessionId)) throw new Error('replay');
          diagnostic=item.diagnostic;identified=true;
          if (item.type === 'hello') {
            // A correlated, validated error is observable without changing the
            // established hello rejection/cleanup behavior below.
            if(message.type==='error'){this._control(diagnostic,'server_rejected',message.payload.code);rejectionReported=true;}
            if (message.type !== 'result' || !message.payload.commands || this.sessionId !== null) throw new Error('invalid');
            this.sessionId = message.session_id; this.commands = [...message.payload.commands];
          } else if (message.type === 'result') {
            const hasEntries = Object.hasOwn(message.payload,'entries');
            if (Object.hasOwn(message.payload,'commands') || hasEntries !== (item.type === 'catalog')) throw new Error('invalid');
            if (this.protocolVersion >= 3 && lifecycleCommandsFor(this.protocolVersion).includes(item.type)) {
              if (message.payload.command !== item.type) throw new Error('invalid');
            } else if (this.protocolVersion >= 2 && item.type !== 'catalog' && message.payload.outcome !== OUTCOMES[item.type]) throw new Error('invalid');
          }
          this.hostSequence = message.sequence; this.hostRevision = message.payload.host_revision;
          this.pending.delete(message.request_id); clearTimeout(item.timer);
          if(!rejectionReported)this._control(diagnostic,message.type==='error'?'server_rejected':'result',message.type==='error'?message.payload.code:null,message.type==='result'?message.payload:null);
          this._received(message);
          if (message.type === 'error') item.reject(new Error(message.payload.code)); else item.resolve(message.payload);
          if (message.type === 'result' && (this.protocolVersion >= 3
              ? (message.payload.audit === 'failed' || (message.payload.accepted === true && ['RESET','ABORT'].includes(item.type)))
              : ['RESET','ABORT'].includes(item.type))) this._disconnect();
        } catch { if(!rejectionReported&&(!identified||diagnostic))this._control(diagnostic||this.controlConnection,'validation_failed','invalid');this._disconnect('invalid'); }
      };
      const lost = () => {
        if (generation !== this.generation) return;
        clearTimeout(timer); this._disconnect(); reject(new Error('unavailable'));
      };
      socket.onerror = () => {if(generation!==this.generation)return;this._control(this.controlConnection,'socket_error','unavailable');lost();};
      socket.onclose = event => {
        if(generation!==this.generation)return;
        let code='OTHER';
        try{if(this.onControlDiagnostic){const value=event?.code;if([1000,1001,1002,1003,1005,1006,1007,1008,1009,1010,1011,1012,1013,1014,1015].includes(value))code=value;}}catch{}
        this._control(this.controlConnection,'socket_close','unavailable',null,code);lost();
      };
    });
  }

  _send(type,payload) {
    const diagnostic=this._controlAttempt(type);
    if (!this.socket || this.socket.readyState !== 1 || this.pending.size >= 32 || this.sequence >= 256) {this._control(diagnostic,'local_rejected','limit');return Promise.reject(new Error('limit'));}
    const requestId = nonce();
    let wire;
    try { wire = envelope(type,this.clientId,this.sessionId,requestId,++this.sequence,payload,this.protocolVersion); }
    catch { this._control(diagnostic,'local_rejected','invalid');return Promise.reject(new Error('invalid')); }
    return new Promise((resolve,reject) => {
      const timer = setTimeout(() => {this._control(diagnostic,'request_timeout','expired');this._disconnect('expired');},3000);
      this.pending.set(requestId,{resolve,reject,timer,type,diagnostic});
      try { this.socket.send(wire); } catch { this._control(diagnostic,'local_rejected','OTHER');this._disconnect(); }
    });
  }

  request(type,payload = {}) {
    if (!this.sessionId || !commandsFor(this.protocolVersion).includes(type) || !this.commands.includes(type)) {this._control(this._controlAttempt(type),'local_rejected','unauthorized');return Promise.reject(new Error('unauthorized'));}
    return this._send(type,payload);
  }

  dispose() { this._disconnect(); this.grant = ''; }
}
