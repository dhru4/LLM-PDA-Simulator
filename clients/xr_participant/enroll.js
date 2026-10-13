import {COPY} from './copy.js';
const form=document.querySelector('form'),input=document.querySelector('input'),button=document.querySelector('button'),status=document.querySelector('[role=status]');
button.textContent=COPY.connect;input.setAttribute('aria-label',COPY.connect);
form.addEventListener('submit',async event=>{event.preventDefault();button.disabled=true;const proof=input.value;input.value='';
  try{if(!/^[A-Za-z0-9_-]{43}(?![\s\S])/.test(proof))throw new Error('invalid');
    const response=await fetch('/participant/enroll',{method:'POST',credentials:'same-origin',cache:'no-store',headers:{'Content-Type':'application/json'},body:JSON.stringify({proof})});
    if(!response.ok)throw new Error('unavailable');location.assign('/participant/');
  }catch{status.textContent=COPY.permission_denied;}finally{button.disabled=false;}});
