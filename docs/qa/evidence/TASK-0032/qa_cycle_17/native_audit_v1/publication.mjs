import fs from 'node:fs';import {randomUUID} from 'node:crypto';
export function publish(path,value){
 const temporary=path+'.'+randomUUID()+'.tmp';
 try{fs.writeFileSync(temporary,JSON.stringify(value),{encoding:'utf8',flag:'wx'});fs.renameSync(temporary,path);}
 finally{if(fs.existsSync(temporary))fs.unlinkSync(temporary);}
}
