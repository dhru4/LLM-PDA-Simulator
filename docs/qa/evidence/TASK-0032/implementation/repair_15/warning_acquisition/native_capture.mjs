// Paste in node_repl ONLY after Root admits QA. Bind OUT, PHASE and kitWindow
// from actual reviewed output/phase and unique sky-returned Window beforehand.
// Initialization, in its own first cell: const {sky}=await import('@oai/sky');
// const capture=await import(<absolute frozen ledger.mjs file URL>);
// Selection: sky.list_apps/list_windows then sky.get_window using returned fields.
// No launch, guessed handle, activation, input, accessibility or UI change here.
{
 const ticket=await capture.begin(OUT,PHASE,'native_window');
 const start=capture.stamp();let state=null,error=false;
 try{if(ticket.claim.deadline_utc_ms!==null&&Date.now()>=ticket.claim.deadline_utc_ms)error=true;
  else state=await sky.get_window_state({window:kitWindow,include_screenshot:true,include_text:false});}catch{error=true;}
 const end=capture.stamp(),shots=state?.screenshots??[];
 const row=await capture.finish(ticket,start,end,{dataUrl:shots.length===1?shots[0].url:null,width:shots[0]?.width??null,height:shots[0]?.height??null,returned:shots.length,error});
 nodeRepl.write(JSON.stringify(row)); // Native screenshot autoemits; no second emit.
}
