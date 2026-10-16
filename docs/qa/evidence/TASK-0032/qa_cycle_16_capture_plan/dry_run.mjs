import fs from 'node:fs/promises';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const source = await fs.readFile(new URL('./capture.js', import.meta.url), 'utf8');
const context = vm.createContext({ Date, Error });
vm.runInContext(source, context);
const outputs = [];
for (const suffix of ['resume5', 'resume6']) {
  let now = 0; const images = []; const writes = [];
  const tab = { playwright: { waitForTimeout: async ms => { now += ms; } },
    screenshot: async () => { images.push(now); now += 50; return new Uint8Array(100); } };
  const fakeFs = { writeFile: async (path, bytes, options) => { assert.equal(options.flag, 'wx'); writes.push(path); } };
  const out = 'D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/qa_cycle_16_' + suffix + '/browser';
  const result = await context.captureWarningPaced(tab, fakeFs, out, () => now, { synthetic: true });
  assert.equal(result.frames, 21); assert.equal(result.stopped, null);
  assert.equal(images[0], 0); assert.equal(images.at(-1), 10000); assert.equal(result.elapsedMs, 10050);
  assert.ok(images.every((value, index) => value === index * 500)); assert.ok(writes.every(path => path.startsWith(out + '/')));
  outputs.push({ explicit_output: suffix, frames: result.frames, first_ms: images[0], last_ms: images.at(-1), elapsed_ms: result.elapsedMs });
}
console.log(JSON.stringify({ PASS: true, provenance: 'Pure fake-clock/fake-Tab/fake-filesystem scheduling test; no browser/runtime/capture/filesystem writes', outputs }));
