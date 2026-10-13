// Local fake-Sky/file harness only: no UI, native process, or trial.
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {readyAndCapture,captureOne} from './capture.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const out=path.join(here,'capture_fixture_02');await fs.mkdir(out);
await fs.writeFile(path.join(out,'run_input.json'),JSON.stringify({run_id:'fixture_only'}));
const window={id:123,app:'FAKE_TEST_ONLY',title:'fixture'};
let calls=0;const sky={get_window_state:async({window:w})=>{calls++;return {window:w,screenshots:[{id:'fixture'+calls,url:'data:image/png;base64,AQ=='}]};}};
const result=await readyAndCapture({sky,window,out,
 operatorReady:{run_id:'fixture_only',ready_to_listen:true,actual_native_cockpit_highway_seen:true,interference_or_mute:false,output_endpoint:'FAKE_TEST_ONLY',observed_utc:Date.now()/1000},
 qualification:{actual_native_preview:true,window_id:123,window_app:'FAKE_TEST_ONLY',native_view_identified:'left',observed_utc:Date.now()/1000,capture_gap_practical:true}});
assert.equal(calls,21);assert.equal(result.rows.length,21);assert.equal(result.stop,null);
assert.ok(result.end.monotonic_ms-result.start.monotonic_ms>=10000);
assert.ok(result.end.monotonic_ms-result.start.monotonic_ms<12000);
assert.equal(result.burstBytes,21);
await assert.rejects(readyAndCapture({sky,window,out,operatorReady:{},qualification:{}}));
const ready={run_id:'fixture_only',ready_to_listen:true,actual_native_cockpit_highway_seen:true,interference_or_mute:false,output_endpoint:'FAKE_TEST_ONLY',observed_utc:Date.now()/1000};
const qualified={actual_native_preview:true,window_id:123,window_app:'FAKE_TEST_ONLY',native_view_identified:'left',observed_utc:Date.now()/1000,capture_gap_practical:true};
for(const invalid of [NaN,Infinity,undefined,Date.now()/1000+30,Date.now()/1000-121]){
 await assert.rejects(readyAndCapture({sky,window,out,operatorReady:{...ready,observed_utc:invalid},qualification:qualified}));
 await assert.rejects(readyAndCapture({sky,window,out,operatorReady:ready,qualification:{...qualified,observed_utc:invalid}}));
}
const boundary=await captureOne({sky,window,out,name:'qualification_1',remainingBytes:1});assert.equal(boundary.bytes,1);
await assert.rejects(captureOne({sky,window,out,name:'qualification_2',remainingBytes:0}));
await assert.rejects(fs.stat(path.join(out,'qualification_2.png')));
await assert.rejects(fs.stat(path.join(out,'qualification_2.json')));
console.log(JSON.stringify({result:'PASS',provenance:'fake Sky, no runtime/pixel evidence',frames:21,elapsed_ms:result.end.monotonic_ms-result.start.monotonic_ms,wrong_readiness_rejected:true,explicit_output:out}));
