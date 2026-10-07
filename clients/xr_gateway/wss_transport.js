import { COMMANDS, OUTCOMES, envelope, validate, profile, subprotocol } from './protocol.js';

function nonce() {
  const data = new Uint8Array(16); globalThis.crypto.getRandomValues(data);
  return Array.from(data, x => x.toString(16).padStart(2,'0')).join('');
}

export class WssTransport {
  constructor({endpoint, clientId, grant, WebSocketClass = globalThis.WebSocket, protocolVersion = 1}) {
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
    if (!this.grant) return Promise.reject(new Error('unauthorized'));
    this.sequence = this.hostSequence = 0;
    const generation = this.generation;
    // Standard browser constructor: no custom headers, URL grant or cookies.
    const socket = new this.WebSocketClass(this.endpoint, subprotocol(this.protocolVersion));
    this.socket = socket;
    return new Promise((resolve,reject) => {
      this.connectReject = reject;
      const timer = setTimeout(() => { if (generation === this.generation) this._disconnect('expired'); },3000);
      this.connectTimer = timer;
      socket.onopen = () => {
        if (generation !== this.generation) return;
        this._send('hello',{grant:this.grant,client_nonce:nonce()}).then(result => {
          clearTimeout(timer);
          if (generation === this.generation) { this.connectTimer = null; this.connectReject = null; }
          resolve(result);
        }, error => {clearTimeout(timer); reject(error);});
      };
      socket.onmessage = event => {
        if (generation !== this.generation) return;
        try {
          const message = validate(event.data,true,this.protocolVersion);
          const item = this.pending.get(message.request_id);
          if (!item || message.client_id !== this.clientId || message.sequence <= this.hostSequence || (this.sessionId && message.session_id !== this.sessionId)) throw new Error('replay');
          if (item.type === 'hello') {
            if (message.type !== 'result' || !message.payload.commands || this.sessionId !== null) throw new Error('invalid');
            this.sessionId = message.session_id; this.commands = [...message.payload.commands];
          } else if (message.type === 'result') {
            const hasEntries = Object.hasOwn(message.payload,'entries');
            if (Object.hasOwn(message.payload,'commands') || hasEntries !== (item.type === 'catalog')) throw new Error('invalid');
            if (this.protocolVersion === 3 && ['START','RESET','ABORT'].includes(item.type)) {
              if (message.payload.command !== item.type) throw new Error('invalid');
            } else if (this.protocolVersion >= 2 && item.type !== 'catalog' && message.payload.outcome !== OUTCOMES[item.type]) throw new Error('invalid');
          }
          this.hostSequence = message.sequence; this.hostRevision = message.payload.host_revision;
          this.pending.delete(message.request_id); clearTimeout(item.timer);
          this._received(message);
          if (message.type === 'error') item.reject(new Error(message.payload.code)); else item.resolve(message.payload);
          if (message.type === 'result' && (this.protocolVersion === 3
              ? (message.payload.audit === 'failed' || (message.payload.accepted === true && ['RESET','ABORT'].includes(item.type)))
              : ['RESET','ABORT'].includes(item.type))) this._disconnect();
        } catch { this._disconnect('invalid'); }
      };
      socket.onerror = socket.onclose = () => {
        if (generation !== this.generation) return;
        clearTimeout(timer); this._disconnect(); reject(new Error('unavailable'));
      };
    });
  }

  _send(type,payload) {
    if (!this.socket || this.socket.readyState !== 1 || this.pending.size >= 32 || this.sequence >= 256) return Promise.reject(new Error('limit'));
    const requestId = nonce();
    let wire;
    try { wire = envelope(type,this.clientId,this.sessionId,requestId,++this.sequence,payload,this.protocolVersion); }
    catch { return Promise.reject(new Error('invalid')); }
    return new Promise((resolve,reject) => {
      const timer = setTimeout(() => this._disconnect('expired'),3000);
      this.pending.set(requestId,{resolve,reject,timer,type});
      try { this.socket.send(wire); } catch { this._disconnect(); }
    });
  }

  request(type,payload = {}) {
    if (!this.sessionId || !COMMANDS.includes(type) || !this.commands.includes(type)) return Promise.reject(new Error('unauthorized'));
    return this._send(type,payload);
  }

  dispose() { this._disconnect(); this.grant = ''; }
}
