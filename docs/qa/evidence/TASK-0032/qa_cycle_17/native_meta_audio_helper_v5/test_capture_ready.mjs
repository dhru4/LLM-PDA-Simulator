// Fake native readiness/Sky fixture. No UI, playback, Kit, or trial.
import fs from 'node:fs/promises';import path from 'node:path';import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';import {readyAndCapture} from './capture.mjs';
const out=path.join(path.dirname(fileURLToPath(import.meta.url)),'capture_ready_fixture');await fs.mkdir(out);
const window={id:123,app:'FAKE_FIXTURE',title:'fake'};
await fs.writeFile(path.join(out,'run_input.json'),JSON.stringify({run_id:'current'}));
await fs.writeFile(path.join(out,'capture_ready_request.json'),JSON.stringify({run_id:'current',utc:Date.now()/1000-10}));
await fs.writeFile(path.join(out,'qualification_attempt_1.json'),JSON.stringify({usable_timing:true,window}));
const qualification={actual_native_preview:true,actual_native_cockpit_highway_seen:true,window_id:123,window_app:'FAKE_FIXTURE',native_view_identified:'left',observed_utc:Date.now()/1000,capture_gap_practical:true,timing_receipt:'qualification_attempt_1.json'};
let calls=0;const sky={get_window_state:async()=>{calls++;return {window,screenshots:[{id:'fake'+calls,url:'data:image/png;base64,AQ=='}]};}};
for(const delta of [{observed_utc:NaN},{observed_utc:Infinity},{observed_utc:Date.now()/1000+30},{observed_utc:Date.now()/1000-121},{actual_native_cockpit_highway_seen:false},{window_id:456},{capture_gap_practical:false}]){
 await assert.rejects(readyAndCapture({sky,window,out,runId:'current',qualification:{...qualification,...delta}}));
}
await assert.rejects(readyAndCapture({sky,window,out,runId:'old',qualification}));
assert.equal(calls,0);await assert.rejects(fs.stat(path.join(out,'capture_ready.json')));
const result=await readyAndCapture({sky,window,out,runId:'current',qualification});
assert.equal(result.rows.length,21);assert.equal(result.stop,null);
const receipt=JSON.parse(await fs.readFile(path.join(out,'capture_ready.json'),'utf8'));
assert.equal(receipt.run_id,'current');assert.equal(receipt.native_capture_qualified,true);
for(const key of ['ready_to_listen','heard','output_endpoint','interference_or_mute'])assert.equal(key in receipt,false);
console.log(JSON.stringify({result:'PASS',invalid_cases:8,valid_capture_frames:21,elapsed_ms:result.end.monotonic_ms-result.start.monotonic_ms,provenance:'fake Sky/native receipt; no actual pixels, audio, runtime, or trial',listening_fields_absent:true}));
