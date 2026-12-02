import {test} from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';

test('browser core exists', () => assert.ok(existsSync(new URL('../web/core.mjs', import.meta.url))));

test('story words survive splitting; disabled adaptation has uniform pauses', async () => {
  const {planStory} = await import('../web/core.mjs');
  const text = 'Bir varmış, bir yokmuş… “Kim var orada?”\n\n' + 'orman ' .repeat(100);
  const parts = planStory(text, {style:'fairy',speed:1,pause:0.4,adaptive:false});
  assert.equal(parts.map(p=>p.text).join(' ').split(/\s+/u).filter(Boolean).join(' '), text.split(/\s+/u).filter(Boolean).join(' '));
  assert.ok(parts.every(p=>p.text.length<=180));
  assert.ok(parts.slice(0,-1).every(p=>p.pause===0.52 || p.pause===0.06));
});

test('WAV has valid PCM header, finite clipped samples and pauses', async () => {
  const {encodeWav} = await import('../web/core.mjs');
  const result = encodeWav([{audio: new Float32Array([2, -2, NaN]),pause:0.1}], 100);
  const v = new DataView(result);
  assert.equal(new TextDecoder().decode(new Uint8Array(result,0,4)), 'RIFF');
  assert.equal(v.getUint32(24,true),100);
  assert.equal(v.getUint32(40,true),26);
  assert.equal(v.getInt16(44,true),32767);
  assert.equal(v.getInt16(46,true),-32768);
  assert.equal(v.getInt16(48,true),0);
});

test('tempo conversion changes duration with bounded finite samples',async()=>{
  const {changeTempo}=await import('../web/core.mjs');
  const output=changeTempo(Float32Array.from([0,0.5,1,0.5,0,-0.5,-1,-0.5]),2);
  assert.equal(output.length,4);
  assert.deepEqual([...output],[0,1,0,-1]);
});
