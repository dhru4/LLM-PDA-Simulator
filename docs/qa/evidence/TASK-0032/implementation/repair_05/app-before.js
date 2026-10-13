import {COPY} from './copy.js';
import {InterfaceClient} from './client.js';
import {Interaction,developerControls} from './interaction.js';
import {XRView} from './media.js';

export class ParticipantApp {
  constructor({client,interaction,view,render=()=>{},setTimer=globalThis.setInterval.bind(globalThis),clearTimer=globalThis.clearInterval.bind(globalThis)}){
    Object.assign(this,{client,interaction,view,render,setTimer,clearTimer});
    this.entries=[];this.cursor=0;this.next=null;this.modal=null;this.busy=false;this.feedback='';this.timer=null;this.generation=0;this.closed=false;this.revision=null;
    client.onStatus=()=>{if(this.revision!==client.hostRevision){this.interaction.cancel();this.revision=client.hostRevision;if(this.modal){this.modal=null;this.feedback=COPY.stale_selection;}}if(!this.busy&&!this.closed&&client.status&&!client.status.connected){this.feedback=COPY.disconnected;this.stopPolling();}this.paint();};
  }
  paint(){this.render(this.content());}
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
  stopPolling(){if(this.timer!==null)this.clearTimer(this.timer);this.timer=null;}
  async connect(){
    if(this.busy||this.closed)return;const generation=this.generation;this.busy=true;this.feedback=COPY.connecting;this.paint();
    try{await this.client.connect();if(this.closed||generation!==this.generation)return;await this.load(0);if(this.closed||generation!==this.generation)return;this.feedback='';this.stopPolling();
      this.timer=this.setTimer(()=>{if(!this.busy&&!this.closed&&this.client.sessionId)void this.client.refresh().catch(()=>{this.feedback=COPY.disconnected;this.stopPolling();this.paint();});},1000);
    }catch{this.feedback=COPY.simulator_unavailable;}finally{this.busy=false;this.paint();}
  }
  async load(cursor){const generation=this.generation,result=await this.client.catalog(cursor);if(this.closed||generation!==this.generation)throw new Error('unavailable');this.interaction.cancel();this.entries=result.entries.slice(0,2);this.cursor=cursor;this.next=result.next_cursor;}
  async activate(id){
    if(this.closed||this.busy)return;
    if(id==='cancel'){this.modal=null;this.interaction.cancel();this.paint();return;}
    if(id!=='confirm'&&id!=='exit'&&(!this.view.session||!this.view.streaming))return;
    if(['start','reset','exit'].includes(id)){this.modal=id;this.modalRevision=this.client.hostRevision;this.interaction.cancel();this.paint();return;}
    if(id==='confirm'){const action=this.modal,revision=this.modalRevision;this.interaction.cancel();
      try{await this.client.refresh();}catch{this.modal=null;this.feedback=COPY.disconnected;this.paint();return;}
      this.modal=null;if(revision!==this.client.hostRevision){this.feedback=COPY.stale_selection;this.paint();return;}
      if(action)await this.perform(action,revision);return;}
    if(id==='prepare'||id.startsWith('select:')){await this.perform(id);return;}
    if(id==='next'&&this.next!==null||id==='previous'&&this.cursor>0){this.busy=true;try{await this.load(id==='next'?this.next:Math.max(0,this.cursor-2));}catch{this.feedback=COPY.simulator_unavailable;}finally{this.busy=false;this.paint();}}
  }
  async perform(action,expectedRevision=null){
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
  async dispose(){this.closed=true;this.generation++;this.modal=null;this.stopPolling();this.interaction.cancel();this.client.dispose();await this.view.leave();this.entries=[];}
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

async function mount(){
  const controls=document.querySelector('#controls'),status=document.querySelector('#status'),canvas=document.querySelector('canvas');
  const connect=document.querySelector('#connect'),enter=document.querySelector('#enter');connect.textContent=COPY.connect;enter.textContent=COPY.enter_xr;enter.disabled=true;
  let app=null,developer=null,configuration=null,uncertain=false,device=null;
  const stopDeveloper=()=>{developer?.dispose();developer=null;};
  const display=content=>{
    status.textContent=content.title;controls.replaceChildren();
    for(const item of content.buttons){const button=document.createElement('button');button.textContent=item.label;button.disabled=!!item.disabled;if(Object.hasOwn(item,'selected'))button.setAttribute('aria-pressed',String(item.selected));button.addEventListener('click',()=>void app.activate(item.id));controls.append(button);}
    const footer=document.querySelector('#sources');footer.replaceChildren(...content.footer.map(text=>{const p=document.createElement('p');p.textContent=text;return p;}));
    const catalog=document.querySelector('#catalog');catalog.replaceChildren(...app.entries.map(entry=>{const p=document.createElement('p');p.textContent=entry.description;return p;}));
  };
  connect.addEventListener('click',async()=>{
    connect.disabled=true;
    try{
      if(!app||app.closed){
        uncertain=uncertain||!!app?.client.uncertain;stopDeveloper();
        configuration=await bootstrap();const client=new InterfaceClient(configuration);
        client.uncertain=uncertain;
        const simulated=location.search==='?dev=iwer'&&configuration.development_enabled;
        const interaction=new Interaction({activate:id=>void app.activate(id),simulated});
        if(simulated&&!device){await new Promise((resolve,reject)=>{const script=document.createElement('script');script.src='/participant/xr_participant/vendor/iwer.min.js';script.onload=resolve;script.onerror=reject;document.head.append(script);});
          device=new globalThis.IWER.XRDevice(globalThis.IWER.metaQuest3);device.primaryInputMode='hand';device.stereoEnabled=true;device.position.set(0,1.6,0);device.installRuntime();}
        const view=new XRView({canvas,interaction,content:()=>app.content(),onEnd:stopDeveloper,onLost:()=>{app.feedback=COPY.stream_lost;app.paint();},onFrame:()=>developer?.frame()});
        const next=new ParticipantApp({client,interaction,view,render:content=>{if(app===next)display(content);}});app=next;
      }
      await app.connect();enter.disabled=!app.client.sessionId;
    }catch{status.textContent=COPY.simulator_unavailable;}finally{connect.disabled=false;}
  });
  enter.addEventListener('click',async()=>{enter.disabled=true;try{
    if(device&&!developer){const region=document.querySelector('#developer');region.hidden=false;developer=developerControls({device,region:region.querySelector('div'),interaction:app.interaction});}
    await app.view.enter(configuration.media);
  }catch(error){stopDeveloper();app.feedback=error.name==='NotAllowedError'?COPY.permission_denied:COPY.xr_unavailable;app.paint();}finally{enter.disabled=false;}});
  window.addEventListener('pagehide',()=>{stopDeveloper();void app?.dispose();},{once:true});
}
if(typeof document!=='undefined'&&document.querySelector('#participant'))void mount();
