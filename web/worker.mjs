import {planStory,changeTempo,encodeWav} from './core.mjs';
import {pipeline,env} from '@huggingface/transformers';
const MODEL='payam1394/traxlate-mms-tts-tur';
const REVISION='32a99509b3fd590192551916370d3eb6fb692d71';
let synth=null, cancelled=false, working=false;
const send=(type,data={})=>self.postMessage({type,...data});

async function load() {
  if(synth)return;
  send('progress',{progress:1,message:'Ses motoru tarayıcıya yükleniyor…'});
  env.allowLocalModels=false;
  env.backends.onnx.wasm.numThreads=1;
  env.backends.onnx.wasm.proxy=false;
  synth=await pipeline('text-to-speech',MODEL,{
    revision:REVISION,device:'wasm',dtype:'q8',
    progress_callback:event=>{
      if(event.status==='progress')send('progress',{progress:Math.round(event.progress||0),message:`Ses dosyaları hazırlanıyor: ${event.file} · %${Math.round(event.progress||0)}`});
    }
  });
}

self.onmessage=async({data})=>{
  if(data.type==='cancel'){cancelled=true;return;}
  if(working)return;
  working=true;cancelled=false;
  try {
    if(data.type==='setup') {await load();send('ready');return;}
    if(data.type!=='generate')return;
    if(!synth)throw Error('Önce ses modelini hazırla.');
    const parts=planStory(data.text,data.options),chunks=[];
    let sampleRate=16000;
    for(let i=0;i<parts.length;i++) {
      await new Promise(resolve=>setTimeout(resolve,0));
      if(cancelled){send('cancelled');return;}
      send('progress',{progress:Math.round(i*100/parts.length),message:`Bölüm ${i+1} / ${parts.length} seslendiriliyor…`});
      const output=await synth(parts[i].text);
      sampleRate=output.sampling_rate;
      chunks.push({audio:changeTempo(output.audio,parts[i].speed),pause:parts[i].pause});
    }
    await new Promise(resolve=>setTimeout(resolve,0));
    if(cancelled){send('cancelled');return;}
    const wav=encodeWav(chunks,sampleRate);
    self.postMessage({type:'done',wav,segments:parts.length},[wav]);
  }catch(error){send('error',{message:error.message||String(error)});}
  finally{working=false;}
};
