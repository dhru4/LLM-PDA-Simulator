// Exact production sink extraction; only name and output-return adapted for QA sanitization.
export function finiteSchema(enabled){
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
          if(!['sdk_stream_stopped','webgl_context_lost','frame'].includes(safe.trigger))return;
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
      return line;
    }catch{} // Optional evidence, including a failing console, has no application authority.
  };
}

