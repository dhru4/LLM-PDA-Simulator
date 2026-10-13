import {finiteSchema} from './diagnostic_schema.mjs';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';

const prefixes=['XRView failure ','XRControl outcome '];
export function sanitize(entry){
  if(entry?.level!=='info'||typeof entry.message!=='string'||Buffer.byteLength(entry.message,'utf8')>512)return null;
  const prefix=prefixes.find(p=>entry.message.startsWith(p));if(!prefix)return null;
  try{
    const value=JSON.parse(entry.message.slice(prefix.length));
    const canonical=finiteSchema(true)(value);
    if(typeof canonical!=='string'||!canonical.startsWith(prefix))return null;
    // Timestamp is the host tool's metadata, never page text/URL. Invalid times are omitted.
    const timestamp=typeof entry.timestamp==='number'&&Number.isFinite(entry.timestamp)?entry.timestamp:
      typeof entry.timestamp==='string'&&/^\d{4}-\d\d-\d\dT[\d:.]+Z$/.test(entry.timestamp)?entry.timestamp:null;
    return {level:'info',timestamp,prefix,record:JSON.parse(canonical.slice(prefix.length))};
  }catch{return null;}
}

export function createCollector(){
  let calls=0;
  return async function collectDiagnostics(tab,out,label){
    if(typeof tab?.dev?.logs!=='function')throw new Error('documented_console_API_unavailable');
    if(typeof out!=='string'||!out.endsWith('/qa_cycle_18_deleted_program_reentry_v1_resume1')||!/^[a-z0-9_]{1,48}$/.test(label))throw new Error('explicit_output_required');
    if(calls>=12)throw new Error('console_call_bound');calls++;
    const started=new Date().toISOString(),records=[];let rejected=0;
    for(const filter of prefixes){
      const entries=await tab.dev.logs({filter,levels:['info'],limit:64});
      if(!Array.isArray(entries)||entries.length>64)throw new Error('console_result_bound');
      for(const entry of entries){const safe=sanitize(entry);if(safe)records.push(safe);else rejected++;}
    }
    const result={started,ended:new Date().toISOString(),call:calls,records,rejected,empty_is_not_causal_proof:records.length===0};
    await writeFile(join(out,'console_'+label+'.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
    return {call:calls,accepted:records.length,rejected};
  };
}
