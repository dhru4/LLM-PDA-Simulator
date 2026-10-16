// Strict transport-neutral wire contract. No world or scientific inputs.
export const SUBPROTOCOL = 'llmpda.xr.control.v1';
export const OUTCOMES = Object.freeze({status:'status',select:'selected',START:'started',RESET:'reset',ABORT:'aborted'});
export const COMMANDS = Object.freeze(['status', 'catalog', 'select', 'START', 'RESET', 'ABORT']);
const id = /^[A-Za-z][A-Za-z0-9_.-]{0,47}$/;
const hex = /^[0-9a-f]{32}$/;
const grant = /^[A-Za-z0-9_-]{43}$/;
const states = new Set(['UNAVAILABLE','EMPTY','LOADED','VALIDATED','PREFLIGHTED','RESOLVED','ARMED','RUNNING','FINALIZED','ABORTED','FAULTED']);
const codes = new Set(['invalid','unauthorized','unavailable','expired','replay','busy','limit','stale','not_ready','rejected','internal']);
const v2Codes = new Set([...codes,'unknown_selection','invalid_state','load_failed']);
const v3Codes = new Set([...v2Codes,'cancelled','audit_unavailable','audit_failed']);
const lifecycleCommands = ['START','RESET','ABORT'];
const resultingStates = new Set(['IDLE','READY','RUNNING','COMPLETED','ABORTED','FAULTED','UNAVAILABLE']);
const reasons = new Set(['none','unavailable','no_selection','invalid_state','not_prepared','stale','not_ready','unauthorized']);
const flags = ['connected','scenarioLoaded','ready','running','completed','aborted','startAllowed','resetAllowed'];
const bytes = value => new TextEncoder().encode(value).length;
const integer = (x, low = 0, high = Number.MAX_SAFE_INTEGER) => Number.isSafeInteger(x) && x >= low && x <= high;
function require(ok) { if (!ok) throw new Error('invalid'); }
function match(re, value) { return typeof value === 'string' && re.exec(value)?.[0] === value; }
export function profile(version) { require(Number.isInteger(version) && [1,2,3,4].includes(version)); return version; }
export function commandsFor(version) { return profile(version) === 4 ? [...COMMANDS,'PREPARE'] : COMMANDS; }
export function lifecycleCommandsFor(version) { return profile(version) === 4 ? [...lifecycleCommands,'PREPARE'] : lifecycleCommands; }
export function subprotocol(version = 1) { return `llmpda.xr.control.v${profile(version)}`; }
function exact(value, keys) {
  require(value !== null && typeof value === 'object' && !Array.isArray(value));
  require(Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k)));
}

// JSON.parse alone discards duplicate keys. This bounded scanner rejects them first.
export function strictJSON(text) {
  require(typeof text === 'string' && bytes(text) <= 2048);
  let pos = 0;
  const ws = () => { while (/[\x20\t\r\n]/.test(text[pos] ?? '\0')) pos++; };
  function string() {
    const begin = pos++;
    while (pos < text.length) {
      const c = text[pos++];
      if (c === '\\') { pos++; continue; }
      if (c === '"') {
        const value = JSON.parse(text.slice(begin, pos));
        require(!/[\uD800-\uDFFF]/u.test(value.replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]/g, '')));
        return value;
      }
    }
    throw new Error('invalid');
  }
  function value(depth, name = '') {
    ws();
    const c = text[pos];
    if (c === '{' || c === '[') {
      require(depth <= 3);
      pos++;
      const object = c === '{', end = object ? '}' : ']';
      const result = object ? Object.create(null) : [];
      ws();
      if (text[pos] === end) { pos++; return result; }
      for (;;) {
        ws();
        let key;
        if (object) {
          require(text[pos] === '"'); key = string(); ws();
          require(!Object.hasOwn(result, key) && !['__proto__','prototype','constructor'].includes(key));
          require(text[pos++] === ':');
        }
        const item = value(depth + 1, key);
        if (object) result[key] = item; else result.push(item);
        ws();
        if (text[pos] === end) { pos++; break; }
        require(text[pos++] === ',');
      }
      return result;
    }
    if (c === '"') return string();
    const begin = pos;
    while (pos < text.length && !/[\s,}\]]/.test(text[pos])) pos++;
    require(pos > begin);
    const literal = text.slice(begin, pos);
    const result = JSON.parse(literal);
    if (['version','sequence','host_revision','cursor','epoch','next_cursor'].includes(name) && typeof result === 'number') require(/^-?\d+$/.test(literal));
    require(typeof result !== 'number' || Number.isFinite(result));
    return result;
  }
  const result = value(0); ws(); require(pos === text.length); return result;
}

export function safeStatus(value, version = 2) {
  const currentFlags=version===4?[...flags,'prepareAllowed','preparing']:flags;
  exact(value,[...currentFlags,'selected_id','reason']);
  require(currentFlags.every(key => typeof value[key] === 'boolean') && (value.selected_id === null || match(id,value.selected_id)) && reasons.has(value.reason));
  return value;
}

export function safeText(value, maximum = 80) {
  require(typeof value === 'string' && [...value].length >= 1 && [...value].length <= maximum && bytes(value) <= 160);
  const obviousUri=/(?<![A-Za-z0-9+.-])(?:file|data|javascript|http|https|ws|wss|mailto|urn|ftp|ftps|tel|sms|about|blob):/i.test(value);
  require(!/[\p{Cc}\p{Cf}\p{Cs}/\\<>]/u.test(value) && !value.includes('://') && !obviousUri && !/^[A-Za-z]:/.test(value));
}

function v2Response(kind,p,version=2) {
  if (kind === 'error') {
    exact(p,['code','host_revision','status']); require((version>=3?v3Codes:v2Codes).has(p.code)); safeStatus(p.status,version);
  } else if (Object.hasOwn(p,'commands')) {
    exact(p,version===4?['version','commands','host_revision','status']:['version','commands','host_revision']);
    require(p.version === version && Array.isArray(p.commands) && p.commands.length <= commandsFor(version).length && new Set(p.commands).size === p.commands.length && p.commands.every(x => commandsFor(version).includes(x)));
    if(version===4) safeStatus(p.status,version);
  } else if (Object.hasOwn(p,'entries')) {
    exact(p,['entries','next_cursor','host_revision']);
    require(Array.isArray(p.entries) && p.entries.length <= 2 && (p.next_cursor === null || integer(p.next_cursor,0,63)));
    for (const entry of p.entries) {
      exact(entry,Object.hasOwn(entry,'description') ? ['id','label','description'] : ['id','label']);
      require(match(id,entry.id)); safeText(entry.label);
      if (Object.hasOwn(entry,'description')) safeText(entry.description,160);
    }
  } else if (version>=3 && Object.hasOwn(p,'command')) {
    exact(p,['command','accepted','resulting_state','reason','audit','host_revision','status']);
    require(lifecycleCommandsFor(version).includes(p.command) && typeof p.accepted==='boolean' && resultingStates.has(p.resulting_state) && ['durable','failed'].includes(p.audit));
    require(p.accepted ? p.reason===(p.audit==='durable'?'none':'audit_failed') : v3Codes.has(p.reason));
    safeStatus(p.status,version);
  } else {
    exact(p,['outcome','host_revision','status']);
    require((version>=3?['status','selected']:Object.values(OUTCOMES)).includes(p.outcome)); safeStatus(p.status,version);
  }
  require(integer(p.host_revision));
}

export function validate(raw, server = false, version = 1) {
  profile(version);
  const m = strictJSON(raw);
  const keys = ['version','type','client_id','session_id','request_id','sequence','payload'];
  exact(m, Object.hasOwn(m, 'timestamp') ? [...keys, 'timestamp'] : keys);
  require(m.version === version && match(id,m.client_id) && match(hex,m.request_id) && integer(m.sequence,1));
  require(m.type === 'hello' && !server ? m.session_id === null && m.sequence === 1 : match(hex,m.session_id));
  require(bytes(JSON.stringify(m.payload)) <= 1024);
  const p = m.payload;
  if (m.timestamp) {
    exact(m.timestamp, ['clock_domain','value']);
    require(m.timestamp.clock_domain === 'browser_monotonic_ms' && typeof m.timestamp.value === 'number' && Number.isFinite(m.timestamp.value) && m.timestamp.value >= 0);
  } else require(!Object.hasOwn(m, 'timestamp'));
  if (server) {
    require(['result','error'].includes(m.type));
    if (version >= 2) { v2Response(m.type,p,version); }
    else if (m.type === 'error') {
      exact(p,['code','host_revision','state']); require(codes.has(p.code) && states.has(p.state));
    } else if (Object.hasOwn(p,'commands')) {
      exact(p,['version','commands','host_revision']);
      require(p.version === 1 && Array.isArray(p.commands) && p.commands.length <= 6 && new Set(p.commands).size === p.commands.length && p.commands.every(x => COMMANDS.includes(x)));
    } else if (Object.hasOwn(p,'entries')) {
      exact(p,['entries','next_cursor','host_revision']);
      require(Array.isArray(p.entries) && p.entries.length <= 2 && (p.next_cursor === null || integer(p.next_cursor,0,63)));
      p.entries.forEach(x => { exact(x,['id','label']); require(match(id,x.id) && typeof x.label === 'string' && [...x.label].length >= 1 && [...x.label].length <= 80); });
    } else {
      exact(p,['host_revision','state','epoch','selected_id','ready']);
      require(states.has(p.state) && integer(p.epoch) && (p.selected_id === null || match(id,p.selected_id)) && typeof p.ready === 'boolean');
    }
    require(integer(p.host_revision));
  } else if (m.type === 'hello') {
    exact(p,['grant','client_nonce']); require(match(grant,p.grant) && match(hex,p.client_nonce));
  } else if (m.type === 'status') exact(p,[]);
  else if (m.type === 'catalog') { exact(p,['cursor']); require(integer(p.cursor,0,63)); }
  else {
    require(['select',...lifecycleCommandsFor(version)].includes(m.type));
    exact(p,m.type === 'select' ? ['selection_id','host_revision'] : ['host_revision']);
    require(integer(p.host_revision));
    if (m.type === 'select') require(match(id,p.selection_id));
  }
  return m;
}

export function envelope(type, clientId, sessionId, requestId, sequence, payload, version = 1) {
  const raw = JSON.stringify({version:profile(version),type,client_id:clientId,session_id:sessionId,request_id:requestId,sequence,payload});
  validate(raw,false,version); return raw;
}
