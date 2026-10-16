import fs from 'node:fs';import crypto from 'node:crypto';import assert from 'node:assert/strict';
import {assertCompatibilityStatus} from './compatibility_contract.mjs';
import {LifecycleClient} from '../../../../../clients/xr_gateway/lifecycle_client.js';
import {ParticipantClient} from '../../../../../clients/xr_gateway/participant_client.js';
import {WssTransport} from '../../../../../clients/xr_gateway/wss_transport.js';
const here=new URL('./',import.meta.url),rows=[];
const inputs=[['captured_v1',1,new URL('../qa_cycle_3/compatibility_27af4db35c8642ee94aec620595c9be2/compatibility_v1_client.json',here)],['captured_v2',2,new URL('../../TASK-0030/qa_cycle_2/smoke_484715695576441eae1d05a27e7184b8/client.json',here)]];
for(const [name,version,url] of inputs){const raw=fs.readFileSync(url),value=JSON.parse(raw).status;assertCompatibilityStatus(version,value);rows.push({name,version,result:'PASS',source:url.pathname,sha256:crypto.createHash('sha256').update(raw).digest('hex')});assert.throws(()=>assertCompatibilityStatus(version,{...value,outcome:version===1?'status':'wrong'}));assert.throws(()=>assertCompatibilityStatus(version,{...value,unexpected:true}));assert.throws(()=>assertCompatibilityStatus(version===1?2:1,value));}
assert.equal(typeof LifecycleClient,'function');assert.equal(typeof ParticipantClient,'function');assert.equal(typeof WssTransport,'function');
fs.writeFileSync(new URL('contract_preflight.json',here),JSON.stringify({result:'PASS',runtime:process.version,provenance:'New corrected QA branch checked against immutable captured v1/v2 responses; not native execution or inherited compatibility PASS',inputs:rows,negative_assertions:6,production_imports:['LifecycleClient','ParticipantClient','WssTransport']},null,2));
