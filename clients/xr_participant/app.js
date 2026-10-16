import {COPY} from './copy.js';
import {InterfaceClient} from './client.js';
import {Interaction,developerControls} from './interaction.js';
import {XRView} from './media.js';

export class ParticipantApp {
  constructor({client,interaction,view,render=()=>{},setTimer=globalThis.setInterval.bind(globalThis),clearTimer=globalThis.clearInterval.bind(globalThis)}){
    Object.assign(this,{client,interaction,view,render,setTimer,clearTimer});
    this.entries=[];this.cursor=0;this.next=null;this.modal=null;this.busy=false;this.feedback='';this.timer=null;this.polling=null;this.generation=0;this.closed=false;this.revision=null;
    client.onStatus=()=>{if(this.revision!==client.hostRevision){this.interaction.cancel();this.revision=client.hostRevision;if(this.modal){this.modal=null;this.feedback=COPY.stale_selection;}}if(!this.closed&&client.status?.connected&&this.feedback===COPY.disconnected)this.feedback='';if(!this.busy&&!this.closed&&!this.polling&&client.status&&!client.status.connected){this.feedback=COPY.disconnected;this.stopPolling();}this.paint();};
  }
  paint(){this.render(this.content());}
  xrContent(){
    this.modal=null;this.interaction.cancel();
    const state=this.view.connectionState();
    return {title:state==='Connected'?COPY.connected:state==='Reconnecting'?COPY.reconnecting:COPY.media_disconnected,buttons:[],footer:[],statusOnly:true};
  }
  content(){
    const s=this.client.status,disabled=this.busy||this.client.uncertain||!s?.connected||!this.view.session||!this.view.streaming;
    if(this.modal)return {title:COPY[this.modal+'_confirmation'],buttons:[{id:'confirm',label:COPY.confirm,disabled:this.busy},{id:'cancel',label:COPY.cancel}],footer:[]};
    const title=this.feedback||(s?.running?COPY.running:s?.completed?COPY.complete:s?.preparing?COPY.preparing:s?.ready?COPY.ready:s?.reason==='unavailable'?COPY.simulator_unavailable:this.entries.length===0?COPY.no_demos:COPY.choose);
    const buttons=[];
    if(!s?.running){
      for(const entry of this.entries)buttons.push({id:'select:'+entry.id,label:entry.label,selected:s?.selected_id===entry.id,disabled:disabled||s?.preparing});
      buttons.push({id:'previous',label:COPY.previous,disabled:disabled||this.cursor===0},{id:'next',label:COPY.next,disabled:disabled||this.next===null});
      buttons.push({id:'prepare',label:COPY.prepare,disabled:disabled||!s?.prepareAllowed},{id:'start',label:COPY.start,disabled:disabled||!s?.startAllowed});
    }
    buttons.push({id:'reset',label:COPY.reset,disabled:disabled||!s?.resetAllowed},{id:'exit',label:COPY.exit,disabled:this.busy});
    const source=this.interaction.source();
    return {title,buttons,compact:!!s?.running,footer:[COPY.eye_unavailable,source.look==='lost'?COPY.look_unavailable:source.look==='simulated_head'?COPY.simulated_source:COPY.head_source,source.hand==='lost'?COPY.hand_unavailable:COPY.instruction]};
  }
  stopPolling(){this.polling=null;if(this.timer!==null)this.clearTimer(this.timer);this.timer=null;}
  async poll(){
    if(this.timer===null||this.polling||this.busy||this.closed||!this.client.sessionId)return;
    // refresh may synchronously disconnect for planned session renewal. Own its
    // presentation until settlement; authoritative connected=false still gates controls.
    const token={};this.polling=token;let failed=false;
    try{await this.client.refresh();}catch{failed=true;}
    if(this.polling!==token)return;
    this.polling=null;
    if(failed||!this.client.status?.connected){this.feedback=COPY.disconnected;this.stopPolling();this.paint();}
  }
  async connect(){
    if(this.busy||this.closed)return;this.stopPolling();const generation=this.generation;this.busy=true;this.feedback=COPY.connecting;this.paint();
    try{await this.client.connect();if(this.closed||generation!==this.generation)return;await this.load(0);if(this.closed||generation!==this.generation)return;this.feedback='';this.stopPolling();
      const timer=this.setTimer(()=>{if(this.timer===timer)void this.poll();},1000);this.timer=timer;
    }catch{if(!this.closed&&generation===this.generation)this.feedback=COPY.simulator_unavailable;}finally{if(!this.closed&&generation===this.generation){this.busy=false;this.paint();}}
  }
  async load(cursor){const generation=this.generation,result=await this.client.catalog(cursor);if(this.closed||generation!==this.generation)throw new Error('unavailable');this.interaction.cancel();this.entries=result.entries.slice(0,2);this.cursor=cursor;this.next=result.next_cursor;}
  async activate(id){
    if(this.view.session||this.view.starting||this.view.retiring){this.modal=null;this.interaction.cancel();return;}
    if(this.closed||this.busy)return;
    if(id==='cancel'){this.modal=null;this.interaction.cancel();this.paint();return;}
    if(id!=='confirm'&&id!=='exit'&&(!this.view.session||!this.view.streaming))return;
    if(['start','reset','exit'].includes(id)){this.modal=id;this.modalRevision=this.client.hostRevision;this.interaction.cancel();this.paint();return;}
    if(id==='confirm'){const action=this.modal,revision=this.modalRevision,viewGeneration=this.view.generation;this.interaction.cancel();
      try{await this.client.refresh();}catch{this.modal=null;this.feedback=COPY.disconnected;this.paint();return;}
      this.modal=null;if(viewGeneration!==this.view.generation){this.paint();return;}
      if(revision!==this.client.hostRevision){this.feedback=COPY.stale_selection;this.paint();return;}
      if(action)await this.perform(action,revision);return;}
    if(id==='prepare'||id.startsWith('select:')){await this.perform(id);return;}
    if(id==='next'&&this.next!==null||id==='previous'&&this.cursor>0){this.busy=true;try{await this.load(id==='next'?this.next:Math.max(0,this.cursor-2));}catch{this.feedback=COPY.simulator_unavailable;}finally{this.busy=false;this.paint();}}
  }
  async perform(action,expectedRevision=null){
    if(this.view.session||this.view.starting||this.view.retiring){this.modal=null;this.interaction.cancel();return;}
    if(this.busy||this.closed)return;this.busy=true;this.interaction.cancel();this.paint();
    try{
      if(action==='exit'){
        await this.client.refresh();
        if(this.closed)return;
        if(!this.client.status?.connected||this.client.status.reason==='unavailable')throw new Error('stop');
        if(this.client.status.running){
          if(this.client.uncertain)throw new Error('unknown');
          const receipt=await this.client.mutate('ABORT',null,expectedRevision);
          if(this.closed)return;
          if(receipt.accepted!==true||receipt.audit!=='durable')throw new Error('stop');
          await this.client.connect();await this.client.refresh({renew:false});
          if(this.client.status.running||!this.client.status.connected||this.client.status.reason==='unavailable')throw new Error('stop');
        }
        this.feedback=COPY.stopped;await this.dispose();return;
      }
      const command=action.startsWith('select:')?'select':action.toUpperCase();
      const result=await this.client.mutate(command,command==='select'?action.slice(7):null,expectedRevision);
      if(this.closed)return;
      if(result.audit==='failed'){this.feedback=COPY.audit_failed;return;}
      if(Object.hasOwn(result,'accepted')&&!result.accepted)throw new Error('rejected');
      this.feedback='';
      if(command==='RESET'){await this.client.connect();await this.client.refresh({renew:false});await this.load(0);}
    }catch(error){
      this.feedback=action==='exit'?COPY.stop_unconfirmed:this.client.uncertain?COPY.unknown_result:error.message==='stale'?COPY.stale_selection:action==='start'?COPY.start_rejected:action==='reset'?COPY.reset_rejected:COPY.selection_rejected;
    }finally{this.busy=false;this.paint();}
  }
  async dispose(){if(this.closed)return;this.closed=true;this.generation++;this.modal=null;this.stopPolling();this.interaction.cancel();this.client.dispose();await this.view.leave();this.entries=[];}
}

export async function bootstrap(fetchObject=fetch){
  const response=await fetchObject('/participant/bootstrap',{method:'POST',credentials:'same-origin',cache:'no-store',headers:{'Content-Type':'application/json'},body:'{}'});
  if(!response.ok)throw new Error('unavailable');
  const reader=response.body?.getReader();if(!reader)throw new Error('unavailable');
  const chunks=[];let size=0;
  try{for(;;){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>4096){await reader.cancel();throw new Error('unavailable');}chunks.push(value);}}
  finally{reader.releaseLock();}
  const bytes=new Uint8Array(size);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.length;}
  const value=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
  if(!value||Object.keys(value).sort().join(',')!=='clientId,development_enabled,endpoint,grant,media'||typeof value.development_enabled!=='boolean')throw new Error('unavailable');
  return value;
}

export function developmentDiagnostics(enabled){
  if(enabled!==true)return undefined;
  const names=new Set(['NotSupportedError','SecurityError','NotAllowedError','InvalidStateError','OperationError','TypeError','Error','OTHER']);
  const stages=new Set(['ownership_guard','navigator_guard','sdk_factory_guard','request_session','webgl_context',
    'make_xr_compatible','reference_space','xr_layer','panel','secure_origin','sdk_create_session','sdk_connect','frame_schedule','frame']);
  const states=new Set(['Initialized','Connecting','Connected','Disconnecting','Disconnected','Error','UNKNOWN']);
  const legacy=['stage','error_name','session_created','sdk_factory_present','cleanup_error_name'];
  const events=['event','trigger','error_present','error_name','code','reason_code','sdk_state','stream_started','session_created','cleanup','cleanup_error_name'];
  const control=['kind','phase','event','code','close_code','version','elapsed_ms','connected','status_reason','ready','catalog_count'];
  const factory=['kind','error_code'];
  const controlCodes=new Set(['OTHER','invalid','unauthorized','unavailable','expired','replay','busy','limit','stale','not_ready','rejected','internal','unknown_selection','invalid_state','load_failed','cancelled','audit_unavailable','audit_failed']);
  const controlReasons=new Set(['none','unavailable','no_selection','invalid_state','not_prepared','stale','not_ready','unauthorized']);
  let controlCount=0;
  const nullableName=value=>value===null||names.has(value);
  const code=value=>value===null||Number.isSafeInteger(value)&&value>=-2147483648&&value<=4294967295;
  return record=>{
    try{
      if(!record||typeof record!=='object')return;
      const keys=Reflect.ownKeys(record),shape=keys.includes('kind')?(keys.length===factory.length?factory:control):keys.length===legacy.length?legacy:events;
      if(keys.length!==shape.length||keys.some(key=>!shape.includes(key)))return;
      const safe=Object.create(null);
      for(const key of shape){
        const descriptor=Object.getOwnPropertyDescriptor(record,key);
        if(!descriptor||!Object.hasOwn(descriptor,'value'))return; // Never invoke source getters or toJSON.
        safe[key]=descriptor.value;
      }
      if(shape===factory){
        if(safe.kind!=='sdk_factory'||!['RENDERER_INIT','OTHER'].includes(safe.error_code))return;
      }else if(shape===control){
        if(safe.kind!=='control'||!['socket','hello','status','catalog'].includes(safe.phase)||
          !['open','result','server_rejected','request_timeout','connect_timeout','validation_failed','socket_error','socket_close','local_rejected'].includes(safe.event)||
          (safe.code!==null&&!controlCodes.has(safe.code))||
          (safe.close_code!==null&&safe.close_code!=='OTHER'&&![1000,1001,1002,1003,1005,1006,1007,1008,1009,1010,1011,1012,1013,1014,1015].includes(safe.close_code))||
          safe.version!==4||(safe.elapsed_ms!==null&&(!Number.isInteger(safe.elapsed_ms)||safe.elapsed_ms<0||safe.elapsed_ms>15000))||
          typeof safe.connected!=='boolean'||(safe.status_reason!==null&&!controlReasons.has(safe.status_reason))||
          (safe.ready!==null&&typeof safe.ready!=='boolean')||
          (safe.catalog_count!==null&&(!Number.isInteger(safe.catalog_count)||safe.catalog_count<0||safe.catalog_count>2))||controlCount>=24)return;
      }else if(typeof safe.session_created!=='boolean'||!nullableName(safe.cleanup_error_name))return;
      else if(shape===legacy){
        if(!stages.has(safe.stage)||!names.has(safe.error_name)||typeof safe.sdk_factory_present!=='boolean')return;
      }else{
        if(typeof safe.error_present!=='boolean'||typeof safe.stream_started!=='boolean'||!states.has(safe.sdk_state)||
          !code(safe.code)||!code(safe.reason_code)||!nullableName(safe.error_name)||
          (safe.error_present?safe.error_name===null:safe.error_name!==null))return;
        if(safe.event==='stream_started'){
          if(safe.trigger!==null||safe.error_present||safe.code!==null||safe.reason_code!==null||
            !safe.stream_started||safe.cleanup!=='not_applicable'||safe.cleanup_error_name!==null)return;
        }else{
          if(!['sdk_stream_stopped','webgl_context_lost','frame','session_ended','sdk_state'].includes(safe.trigger))return;
          if(safe.event==='view_loss'){
            if(safe.cleanup!=='pending'||safe.cleanup_error_name!==null)return;
          }else if(safe.event==='loss_cleanup'){
            if(!['complete','failed'].includes(safe.cleanup)||
              (safe.cleanup==='complete'?safe.cleanup_error_name!==null:safe.cleanup_error_name===null))return;
          }else return;
        }
      }
      const line=(shape===control?'XRControl outcome ':'XRView failure ')+JSON.stringify(safe);
      if(new TextEncoder().encode(line).byteLength>512)return;
      if(shape===control)controlCount++;
      console.info(line);
    }catch{} // Optional evidence, including a failing console, has no application authority.
  };
}

export function mount({document=globalThis.document,window=globalThis.window,location=globalThis.location,
  bootstrapObject=bootstrap,Client=InterfaceClient,Input=Interaction,View=XRView,App=ParticipantApp,
  developerFactory=developerControls}={}){
  const controls=document.querySelector('#controls'),status=document.querySelector('#status'),canvas=document.querySelector('canvas');
  const connect=document.querySelector('#connect'),enter=document.querySelector('#enter'),exit=document.querySelector('#exit-xr'),reconnect=document.querySelector('#reconnect');
  connect.textContent=COPY.connect;enter.textContent=COPY.enter_xr;exit.textContent=COPY.exit_xr;reconnect.textContent=COPY.reconnect;
  let app=null,developer=null,configuration=null,uncertain=false,device=null,lifetime=0,closed=false,connecting=false,recovery=false;
  const current=(owner,epoch)=>!closed&&lifetime===epoch&&app===owner;
  const nav=()=>{
    const view=app?.view,owned=!!(view?.session||view?.starting||view?.retiring),blocked=closed||connecting||!!app?.busy;
    connect.hidden=recovery;reconnect.hidden=!recovery;connect.disabled=reconnect.disabled=blocked||!!(view?.starting||view?.retiring);
    enter.disabled=blocked||owned||!app||app.closed||!app.client.sessionId||!app.client.status?.connected;
    exit.hidden=!owned;exit.disabled=closed||!owned||!!view?.retiring;
  };
  const stopDeveloper=()=>{developer?.dispose();developer=null;};
  const display=content=>{
    if(closed)return;
    nav();
    status.textContent=content.title;controls.replaceChildren();
    for(const item of content.buttons){const button=document.createElement('button');button.textContent=item.label;button.disabled=!!item.disabled;if(Object.hasOwn(item,'selected'))button.setAttribute('aria-pressed',String(item.selected));button.addEventListener('click',()=>void app.activate(item.id));controls.append(button);}
    const footer=document.querySelector('#sources');footer.replaceChildren(...content.footer.map(text=>{const p=document.createElement('p');p.textContent=text;return p;}));
    const catalog=document.querySelector('#catalog');catalog.replaceChildren(...app.entries.map(entry=>{const p=document.createElement('p');p.textContent=entry.description;return p;}));
  };
  const connectAction=async()=>{
    if(closed||connecting||app?.busy||app?.view.starting||app?.view.retiring)return;
    const epoch=lifetime;connecting=true;nav();
    try{
      if(!app||app.closed){
        uncertain=uncertain||!!app?.client.uncertain;stopDeveloper();
        const loaded=await bootstrapObject();if(closed||epoch!==lifetime)return;
        configuration=loaded;const onDiagnostic=developmentDiagnostics(configuration.development_enabled);
        const simulated=location.search==='?dev=iwer'&&configuration.development_enabled;
        if(simulated&&!device){await new Promise((resolve,reject)=>{const script=document.createElement('script');script.src='/participant/xr_participant/vendor/iwer.min.js';script.onload=resolve;script.onerror=reject;document.head.append(script);});
          if(closed||epoch!==lifetime)return;
          device=new globalThis.IWER.XRDevice(globalThis.IWER.metaQuest3);device.primaryInputMode='hand';device.stereoEnabled=true;device.position.set(0,1.6,0);device.installRuntime();}
        const client=new Client({...configuration,onControlDiagnostic:onDiagnostic});client.uncertain=uncertain;
        const interaction=new Input({activate:id=>void app.activate(id),simulated});
        const view=new View({canvas,interaction,content:()=>next.xrContent(),onDiagnostic,
          onEnd:()=>{if(current(next,epoch))stopDeveloper();},
          onLost:()=>{if(current(next,epoch)){recovery=true;next.feedback=COPY.stream_lost;next.paint();}},
          onState:state=>{if(current(next,epoch)){
            if(state==='lost'||state==='ended')recovery=true;
            if(state==='streaming'){recovery=false;if(next.feedback===COPY.stream_lost||next.feedback===COPY.xr_unavailable){next.feedback='';next.paint();}}
            nav();}},onFrame:()=>developer?.frame()});
        const next=new App({client,interaction,view,render:content=>{if(current(next,epoch))display(content);}});app=next;
      }
      const owner=app;await owner.connect();if(!current(owner,epoch))return;
    }catch{if(!closed&&epoch===lifetime)status.textContent=COPY.simulator_unavailable;}finally{if(!closed&&epoch===lifetime){connecting=false;nav();}}
  };
  connect.addEventListener('click',connectAction);reconnect.addEventListener('click',connectAction);
  enter.addEventListener('click',async()=>{
    nav();if(enter.disabled)return;
    const owner=app,epoch=lifetime;let attempt;
    try{
      owner.modal=null;owner.interaction.cancel();
      if(device&&!developer){const region=document.querySelector('#developer');region.hidden=false;developer=developerFactory({device,region:region.querySelector('div'),interaction:owner.interaction});}
      const pending=owner.view.enter(configuration.media);attempt=owner.view.attempt;nav();await pending;
    }catch(error){if(current(owner,epoch)&&owner.view.attempt===attempt&&!attempt?.lossReported){stopDeveloper();owner.feedback=error.name==='NotAllowedError'?COPY.permission_denied:COPY.xr_unavailable;owner.paint();}}
    finally{if(current(owner,epoch)&&owner.view.attempt===attempt)nav();}
  });
  exit.addEventListener('click',async()=>{
    nav();if(exit.disabled)return;
    const owner=app,epoch=lifetime,attempt=owner.view.attempt;
    owner.modal=null;owner.interaction.cancel();stopDeveloper();
    const complete=failed=>{
      if(!current(owner,epoch)||owner.view.attempt!==attempt)return;
      // Media retirement cannot confirm control or trial state. Preserve its warnings,
      // and consult current control state when replacing only media-owned feedback.
      if(!owner.feedback||[COPY.stream_lost,COPY.xr_unavailable].includes(owner.feedback)){
        owner.feedback=owner.client.uncertain?COPY.unknown_result:
          !owner.client.sessionId||!owner.client.status?.connected?COPY.disconnected:failed?COPY.xr_unavailable:'';
      }
      owner.paint();
    };
    try{await owner.view.leave();complete(false);}
    catch{complete(true);}
    finally{if(current(owner,epoch)&&owner.view.attempt===attempt)nav();}
  });
  window.addEventListener('pagehide',()=>{if(closed)return;closed=true;++lifetime;connecting=false;uncertain=uncertain||!!app?.client.uncertain;stopDeveloper();
    const owner=app;void owner?.dispose().catch(()=>{}).finally(()=>{if(app===owner)nav();});nav();});
  // BFCache restoration requires a fresh explicit authenticated Connect. Never resume XR.
  window.addEventListener('pageshow',()=>{if(!closed)return;closed=false;recovery=true;nav();});
  nav();return {get app(){return app;}};
}
if(typeof document!=='undefined'&&document.querySelector('#participant'))void mount();
