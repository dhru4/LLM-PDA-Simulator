import test from 'node:test';
import assert from 'node:assert/strict';
import {ParticipantApp} from '../../../../../clients/xr_participant/app.js';
import {COPY} from '../../../../../clients/xr_participant/copy.js';

test('overlapping Connect success rejection and recovery retain one owner and no mutation',async()=>{
  let attempts=0,loads=0,mutations=0,refreshes=0,current;
  const timers=new Set();
  const client={status:{connected:false,running:false},sessionId:null,uncertain:true,hostRevision:1,
    connect(){attempts++;return new Promise((resolve,reject)=>{current={resolve:()=>{this.status={...this.status,connected:true};this.sessionId='qa-session';this.onStatus?.();resolve();},reject:()=>{this.status={...this.status,connected:false};this.sessionId=null;reject(Error('unavailable'));}};});},
    async catalog(){loads++;return {entries:[],next_cursor:null};},
    async refresh(){refreshes++;},
    async mutate(){mutations++;throw Error('unexpected mutation');},dispose(){this.sessionId=null;}}
  const app=new ParticipantApp({client,interaction:{cancel(){},source(){return {look:'lost',hand:'lost'};}},
    view:{session:null,streaming:false,async leave(){}},
    setTimer:fn=>{timers.add(fn);return fn;},clearTimer:fn=>timers.delete(fn)});
  try{
    for(const [phase,outcome] of [[1,'resolve'],[2,'reject'],[3,'resolve']]){
      app.feedback=COPY.disconnected;
      const pending=app.connect();
      assert.equal(app.busy,true);assert.equal(attempts,phase);assert.equal(timers.size,0);
      await app.connect();await app.connect();
      assert.equal(attempts,phase,'overlapping calls must not start another connection');
      assert.equal(loads,phase===1?0:1,'catalog must wait for connection settlement');
      assert.equal(app.busy,true);assert.equal(mutations,0);
      current[outcome]();await pending;
      assert.equal(app.busy,false,'rejection and success must both release the pending guard');
      assert.equal(client.uncertain,true,'connection retry must not erase unknown mutation outcome');
      if(outcome==='reject'){
        assert.equal(timers.size,0);assert.equal(app.feedback,COPY.simulator_unavailable);
      }else{
        assert.equal(timers.size,1);assert.equal(app.feedback,'','successful retry clears obsolete loss');
        const poll=[...timers][0];poll();poll();
        for(let i=0;i<4;i++)await Promise.resolve();
        assert.equal(refreshes,phase===1?1:2,'overlapping poll callbacks own one read');
        assert.equal(timers.size,1);
      }
      assert.equal(mutations,0,'Connect cannot select prepare START RESET or ABORT');
    }
    assert.equal(attempts,3);assert.equal(loads,2);
  }finally{await app.dispose();}
  assert.equal(timers.size,0);
});
