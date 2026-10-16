import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {COPY} from '../copy.js';import {bootstrap,developmentDiagnostics} from '../app.js';import {XRView} from '../media.js';import {InterfaceClient} from '../client.js';import {commandsFor,subprotocol,envelope,safeText} from '../../xr_gateway/protocol.js';
test('approved_legacy_and_task9_copy_and_catalog_text_have_no_raw_interpolation',()=>{const approved=JSON.parse(fs.readFileSync(new URL('../../../docs/qa/evidence/TASK-0032/orchestrator/approved_participant_copy.json',import.meta.url),'utf8'));assert.deepEqual(COPY,Object.fromEntries([...approved.strings.map(x=>[x.id,x.text]),['prepare','Prepare'],['reconnecting','Reconnecting'],['media_disconnected','Disconnected']]));for(const text of ['Notice: demo','Demo:example','é'.repeat(80)])assert.doesNotThrow(()=>safeText(text));for(const text of ['file:private','<img>','A\nB','x/y','\ud800'])assert.throws(()=>safeText(text));for(const file of ['app.js','panel.js','enroll.js'])assert.doesNotMatch(fs.readFileSync(new URL('../'+file,import.meta.url),'utf8'),/innerHTML|outerHTML|insertAdjacentHTML/);});
test('grant_cookie_bootstrap_never_uses_url_storage_or_logs',async()=>{let call;const result=await bootstrap(async(...args)=>(call=args,new Response(JSON.stringify({endpoint:'wss://localhost:9443/xr-control',clientId:'xr-client',grant:'A'.repeat(43),media:{},development_enabled:false}))));assert.equal(call[0],'/participant/bootstrap');assert.equal(call[1].method,'POST');assert.equal(call[1].body,'{}');assert.equal(result.grant.length,43);await assert.rejects(bootstrap(async()=>new Response('x'.repeat(4097))));
 for(const file of ['app.js','client.js','enroll.js','media.js']){
  const source=fs.readFileSync(new URL('../'+file,import.meta.url),'utf8');
  assert.doesNotMatch(source,/localStorage|sessionStorage|document\.cookie|sendServerMessage|onServerMessage/);
  if(file!=='app.js')assert.doesNotMatch(source,/console\./);
  else{
   assert.deepEqual(source.match(/console\.[^;\n]+/g),['console.info(line)']);
   assert.match(source,/if\(enabled!==true\)return undefined/);
   assert.match(source,/const line=\(shape===control\?'XRControl outcome ':'XRView failure '\)\+JSON\.stringify\(safe\)/);
   assert.match(source,/new TextEncoder\(\)\.encode\(line\)\.byteLength>512/);
   assert.match(source,/new InterfaceClient\(\{\.\.\.configuration,onControlDiagnostic:onDiagnostic\}\)/);
  }
 }
 // Independently inspect actual diagnostic output, including silent defaults.
 const original=console.info,output=[],secret='SENTINEL-grant-cookie-endpoint-options-stack';
 try{
  console.info=(...args)=>output.push(args);
  for(const enabled of [undefined,false,0,1,'true',true]){
   const before=output.length,error=Object.assign(Error(secret),{name:secret,stack:secret,cause:secret});
   const view=new XRView({canvas:{},interaction:{dispose(){}},content:()=>({}),sdk:{createSession(){}},
    navigatorObject:{xr:{requestSession:()=>Promise.reject(error)}},onDiagnostic:developmentDiagnostics(enabled)});
   await assert.rejects(view.enter({secret}),value=>value===error);
   const record=view.lastFailure;
   assert.deepEqual(record,{stage:'request_session',error_name:'OTHER',session_created:false,sdk_factory_present:true,cleanup_error_name:null});
   assert.equal(output.length-before,enabled===true?1:0);
   assert.ok(JSON.stringify(record).length<256);assert.ok(!JSON.stringify(record).includes(secret));
  }
  assert.equal(output.length,1);assert.equal(output[0].length,1);assert.ok(output[0][0].startsWith('XRView failure '));
  assert.deepEqual(JSON.parse(output[0][0].slice(15)),{stage:'request_session',error_name:'OTHER',session_created:false,sdk_factory_present:true,cleanup_error_name:null});
  const loss={event:'view_loss',trigger:'sdk_stream_stopped',error_present:true,error_name:'OTHER',code:0,reason_code:null,
   sdk_state:'Error',stream_started:false,session_created:true,cleanup:'pending',cleanup_error_name:null};
  for(const enabled of [undefined,false,0,1,'true',true]){
   const before=output.length;developmentDiagnostics(enabled)?.(loss);assert.equal(output.length-before,enabled===true?1:0);
  }
  assert.equal(output.length,2);assert.equal(output[1].length,1);assert.deepEqual(JSON.parse(output[1][0].slice(15)),loss);
  for(const args of output)assert.ok(Buffer.byteLength(args[0],'utf8')<=512);
  assert.ok(!JSON.stringify(output).includes(secret));
  const control={kind:'control',phase:'status',event:'server_rejected',code:'expired',close_code:null,version:4,elapsed_ms:2000,connected:true,status_reason:null,ready:null,catalog_count:null};
  for(const enabled of [undefined,false,0,1,'true'])assert.equal(developmentDiagnostics(enabled),undefined);
  const controlSink=developmentDiagnostics(true),beforeControl=output.length;
  let reads=0;const accessor={...control};Object.defineProperty(accessor,'code',{get(){reads++;return secret;}});
  for(const bad of [accessor,{...control,grant:secret},{...control,toJSON(){reads++;return secret;}},{...control,status_reason:secret},{...control,ready:secret},{...control,catalog_count:3}])controlSink(bad);
  assert.equal(output.length,beforeControl);assert.equal(reads,0);
  for(let n=0;n<30;n++)controlSink(control);
  assert.equal(output.length-beforeControl,24);
  for(const args of output.slice(beforeControl)){assert.equal(args.length,1);assert.ok(args[0].startsWith('XRControl outcome '));assert.ok(Buffer.byteLength(args[0])<=512);assert.deepEqual(JSON.parse(args[0].slice(18)),control);}
  const factory={kind:'sdk_factory',error_code:'RENDERER_INIT'},beforeFactory=output.length;
  for(const enabled of [undefined,false,0,1,'true'])assert.equal(developmentDiagnostics(enabled),undefined);
  const factorySink=developmentDiagnostics(true),factoryAccessor={kind:'sdk_factory'};
  Object.defineProperty(factoryAccessor,'error_code',{get(){reads++;return secret;}});
  for(const bad of [factoryAccessor,{...factory,error_code:secret},{...factory,error_code:{secret}},
   {...factory,message:secret},{...factory,stack:secret},{...factory,options:{secret}},
   {...factory,grant:secret},{...factory,[Symbol(secret)]:true},{...factory,toJSON(){reads++;return secret;}}])factorySink(bad);
  assert.equal(reads,0);assert.equal(output.length,beforeFactory);
  factorySink(factory);factorySink({...factory,error_code:'OTHER'});
  assert.equal(output.length-beforeFactory,2);
  for(const [index,args] of output.slice(beforeFactory).entries()){
   assert.equal(args.length,1);assert.ok(Buffer.byteLength(args[0],'utf8')<=512);
   assert.ok(args[0].startsWith('XRView failure '));
   assert.deepEqual(JSON.parse(args[0].slice(15)),{kind:'sdk_factory',error_code:index===0?'RENDERER_INIT':'OTHER'});
  }
  assert.ok(!JSON.stringify(output).includes(secret));
 }finally{console.info=original;}
});
test('pinned_v4_no_mixed_legacy_or_generic_media_messages',()=>{assert.equal(subprotocol(4),'llmpda.xr.control.v4');assert.ok(commandsFor(4).includes('PREPARE'));for(const version of [1,2,3])assert.throws(()=>envelope('PREPARE','xr-client','a'.repeat(32),'b'.repeat(32),2,{host_revision:1},version));assert.doesNotThrow(()=>envelope('PREPARE','xr-client','a'.repeat(32),'b'.repeat(32),2,{host_revision:1},4));assert.throws(()=>envelope('PREPARE','xr-client','a'.repeat(32),'b'.repeat(32),2,{host_revision:1,gaze:{}},4));});
test('unknown_outcome_latch_survives_reconnect',async()=>{const client=new InterfaceClient({endpoint:'wss://localhost/xr-control',clientId:'xr-client',grant:'A'.repeat(43)});client.status={connected:true,startAllowed:true};client.commands=['START'];client.hostRevision=7;client.refresh=async()=>{};let calls=0;client.request=async()=>{calls++;throw Error('expired');};await assert.rejects(client.mutate('START'));assert.equal(client.uncertain,true);client._disconnected();client.status={connected:true,startAllowed:true};await assert.rejects(client.mutate('START'));assert.equal(calls,1);client.dispose();});
