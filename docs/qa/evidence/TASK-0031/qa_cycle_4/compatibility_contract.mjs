import assert from 'node:assert/strict';

// QA-only version branch. Production transport also validates the incoming wire.
export function assertCompatibilityStatus(version,value){
 assert.ok(Number.isSafeInteger(value.host_revision)&&value.host_revision>=0);
 if(version===1){
  assert.deepEqual(Object.keys(value).sort(),['host_revision','state','epoch','selected_id','ready'].sort());
  assert.ok(!Object.hasOwn(value,'outcome')&&!Object.hasOwn(value,'status'));
  assert.ok(['UNAVAILABLE','EMPTY','LOADED','VALIDATED','PREFLIGHTED','RESOLVED','ARMED','RUNNING','FINALIZED','ABORTED','FAULTED'].includes(value.state));
  assert.ok(Number.isSafeInteger(value.epoch)&&value.epoch>=0);
  assert.equal(typeof value.ready,'boolean');
  assert.ok(value.selected_id===null||typeof value.selected_id==='string');
 }else{
  assert.equal(version,2);
  assert.deepEqual(Object.keys(value).sort(),['outcome','host_revision','status'].sort());
  assert.equal(value.outcome,'status');assert.ok(!Object.hasOwn(value,'state'));
  const flags=['connected','scenarioLoaded','ready','running','completed','aborted','startAllowed','resetAllowed'];
  assert.deepEqual(Object.keys(value.status).sort(),[...flags,'selected_id','reason'].sort());
  for(const flag of flags)assert.equal(typeof value.status[flag],'boolean');
  assert.equal(value.status.connected,true);
  assert.ok(value.status.selected_id===null||typeof value.status.selected_id==='string');
  assert.ok(['none','unavailable','no_selection','invalid_state','not_prepared','stale','not_ready','unauthorized'].includes(value.status.reason));
 }
}
