import test from 'node:test';
import assert from 'node:assert/strict';
import {acquire,projection,closeCode} from './control_client.mjs';
const status={connected:true,scenarioLoaded:false,ready:false,running:false,completed:false,aborted:false,startAllowed:false,resetAllowed:false,prepareAllowed:false,preparing:false,selected_id:null,reason:'no_selection'};
function client(fail=null){
  const calls=[];
  const value={sessionId:'SENTINEL_SESSION',calls,disposed:0,
    async connect(){calls.push('hello');if(fail==='hello')throw new Error('unavailable');return {status};},
    async refresh(options){calls.push(['status',options]);if(fail==='status')throw new Error('expired');return {status};},
    async request(command,payload){calls.push([command,payload]);if(fail==='catalog')throw new Error('SENTINEL_SECRET');return {entries:[{id:'SENTINEL_ID',label:'SENTINEL_LABEL'}]};},
    dispose(){this.disposed++;this.sessionId=null;}};
  return value;
}
test('three_readonly_calls_keep_validated_safe_status_and_drop_all_identifiers',async()=>{
  const instance=client();const rows=await acquire(instance);
  assert.deepEqual(instance.calls,['hello',['status',{renew:false}],['catalog',{cursor:0}]]);
  assert.equal(instance.disposed,1);assert.equal(rows.length,3);
  assert.deepEqual(rows[0].status,{reason:'no_selection',connected:true,ready:false,scenarioLoaded:false});
  assert.equal(rows[2].entry_count,1);assert.equal(JSON.stringify(rows).includes('SENTINEL'),false);
});
test('first_failure_stops_without_retry_and_disposes',async()=>{
  for(const phase of ['hello','status','catalog']){
    const instance=client(phase);const rows=await acquire(instance);
    assert.equal(rows.at(-1).phase,phase);assert.equal(rows.at(-1).outcome,'error');
    assert.equal(instance.calls.length,rows.length);assert.equal(instance.disposed,1);
    assert.equal(rows.at(-1).code,phase==='hello'?'unavailable':phase==='status'?'expired':'OTHER');
    assert.equal(JSON.stringify(rows).includes('SENTINEL'),false);
  }
});
test('status_requires_whole_production_schema_and_allowlisted_reason',()=>{
  for(const value of [{...status,reason:'SENTINEL'}, {...status,connected:'true'}, {...status,extra:'secret'}])assert.throws(()=>projection(value));
  assert.equal(projection(undefined),null);
  assert.equal(closeCode(1006),1006);assert.equal(closeCode('1006'),'OTHER');assert.equal(closeCode('SECRET'),'OTHER');
});
test('malformed_status_and_oversized_catalog_stop_finitely',async()=>{
  const malformed=client();malformed.connect=async()=>({status:{...status,ready:'SENTINEL'}});
  const rows=await acquire(malformed);assert.equal(rows.length,1);assert.equal(rows[0].code,'invalid');assert.equal(malformed.disposed,1);
  const oversized=client();oversized.request=async()=>({entries:[{},{},{}]});
  const result=await acquire(oversized);assert.equal(result[2].code,'invalid');assert.equal(oversized.disposed,1);
});
test('elapsed_values_bounded_and_no_arbitrary_error_leak',async()=>{
  const instance=client('catalog');let now=0;
  const rows=await acquire(instance,()=>now+=100000);
  assert.ok(rows.every(row=>row.elapsed_ms===15000));
  assert.ok(Buffer.byteLength(JSON.stringify({rows,close_code:null,passed:false}))<=4096);
});
