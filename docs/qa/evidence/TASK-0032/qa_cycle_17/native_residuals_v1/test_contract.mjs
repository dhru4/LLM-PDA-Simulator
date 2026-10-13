import assert from 'node:assert/strict';import {assertCompatibilityStatus} from './compatibility_contract.mjs';
const direct={host_revision:1,state:'ARMED',epoch:1,selected_id:null,ready:false};
const flags={connected:true,scenarioLoaded:true,ready:false,running:false,completed:false,aborted:false,startAllowed:false,resetAllowed:true,selected_id:null,reason:'no_selection'};
assertCompatibilityStatus(1,direct);assertCompatibilityStatus(2,{outcome:'status',host_revision:1,status:flags});
assert.throws(()=>assertCompatibilityStatus(1,{outcome:'status',host_revision:1,status:flags}));
assert.throws(()=>assertCompatibilityStatus(2,direct));
assert.throws(()=>assertCompatibilityStatus(2,{outcome:'status',host_revision:1,status:{...flags,private_context:'bad'}}));
assert.throws(()=>assertCompatibilityStatus(1,{...direct,ready:1}));
console.log(JSON.stringify({pass:true,assertions:6,scope:'known direct/wrapped schema branches and privacy rejection; no network/native execution'}));
