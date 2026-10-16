import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import assert from 'node:assert/strict';import {publish} from './publication.mjs';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'task32-ipc-'));
try{const target=path.join(dir,'action.json');assert.equal(fs.existsSync(target),false);publish(target,{action:'prepared'});assert.deepEqual(JSON.parse(fs.readFileSync(target)),{action:'prepared'});assert.deepEqual(fs.readdirSync(dir),['action.json']);console.log(JSON.stringify({pass:true,scope:'atomic final action publication and no temporary residue'}));}
finally{for(const f of fs.readdirSync(dir))fs.unlinkSync(path.join(dir,f));fs.rmdirSync(dir);}
