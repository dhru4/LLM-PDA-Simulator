import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import {fileURLToPath} from 'node:url';
const resolved=new URL('../../../../../clients/xr_gateway/lifecycle_client.js',import.meta.url);
assert.equal(fileURLToPath(resolved).replaceAll('\\','/'),'D:/ov/LLM-PDA-Simulator/clients/xr_gateway/lifecycle_client.js');
const {LifecycleClient}=await import(resolved);assert.equal(typeof LifecycleClient,'function');
assert.ok(fs.readFileSync(new URL('smoke_client.mjs',import.meta.url),'utf8').includes('../../../../../clients/xr_gateway/lifecycle_client.js'));
fs.writeFileSync(new URL('production_import_preflight.json',import.meta.url),JSON.stringify({passed:true,runtime:process.version,executable:process.execPath,module:fileURLToPath(resolved),sha256:crypto.createHash('sha256').update(fs.readFileSync(resolved)).digest('hex')},null,2));
