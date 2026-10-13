// Paste in managed cua_repl ONLY after Root admits QA. Bind OUT/PHASE and the
// existing participantTab from actual current tab/URL confirmation beforehand.
// Import frozen ledger.mjs via its exact file URL for evidence bookkeeping only.
// Public underlying Tab.screenshot matches the prior QA persistence procedure.
{
 const ticket=await capture.begin(OUT,PHASE,'browser_stereo');
 const start=capture.stamp();let bytes=null,error=false;
 try{if(ticket.claim.deadline_utc_ms!==null&&Date.now()>=ticket.claim.deadline_utc_ms)error=true;
  else bytes=await participantTab.screenshot({fullPage:false});}catch{error=true;}
 const end=capture.stamp();
 const row=await capture.finish(ticket,start,end,{bytes,returned:bytes===null?0:1,error});
 nodeRepl.write(JSON.stringify(row)); // Keep payload in the exclusive JPEG file.
}
