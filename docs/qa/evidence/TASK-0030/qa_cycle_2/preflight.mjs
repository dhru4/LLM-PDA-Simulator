import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import {fileURLToPath} from 'node:url';
const spec='../../../../../clients/xr_gateway/participant_client.js';const resolved=new URL(spec,import.meta.url);const expected='D:/ov/LLM-PDA-Simulator/clients/xr_gateway/participant_client.js';
assert.equal(fileURLToPath(resolved).replaceAll('\\','/'),expected);assert.ok(fs.readFileSync(new URL('smoke_client.mjs',import.meta.url),'utf8').includes(spec));
assert.ok(fs.readFileSync(new URL('feature_client.mjs',import.meta.url),'utf8').includes(spec));
const production=await import(resolved);assert.equal(typeof production.ParticipantClient,'function');
fs.writeFileSync(new URL('production_import_preflight.json',import.meta.url),JSON.stringify({passed:true,runtime:process.version,executable:process.execPath,module:fileURLToPath(resolved),sha256:crypto.createHash('sha256').update(fs.readFileSync(resolved)).digest('hex')},null,2));
