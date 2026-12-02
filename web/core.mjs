export function planStory(text, {style='natural',speed=1,pause=0.4,adaptive=true}={}) {
  const styles={natural:[1,1],fairy:[0.95,1.3],documentary:[0.97,1.15]};
  if(typeof text!=='string'||!text.trim()||text.length>10000) throw Error('1–10.000 karakter arasında bir hikâye yaz.');
  if(!styles[style]||!Number.isFinite(speed)||speed<0.7||speed>1.3||!Number.isFinite(pause)||pause<0||pause>1.5) throw Error('Anlatım ayarları geçerli değil.');
  const [base,spacing]=styles[style];
  const result=[];
  const segmenter=new Intl.Segmenter('tr',{granularity:'sentence'});
  for(const paragraph of text.trim().split(/\n\s*\n/u)) {
    const start=result.length;
    for(const {segment} of segmenter.segment(paragraph)) {
      const sentence=segment.trim().replace(/\s+/gu,' ');
      if(!sentence)continue;
      const parts=[];
      let remaining=sentence;
      while(remaining.length>180) {
        let end=remaining.lastIndexOf(' ',180);
        if(end<1)end=180;
        parts.push(remaining.slice(0,end));
        remaining=remaining.slice(end).trimStart();
      }
      if(remaining)parts.push(remaining);
      const factor=adaptive?(sentence.includes('!')?1.05:sentence.includes('…')?0.97:1):1;
      parts.forEach((part,i)=>result.push({text:part,speed:Math.min(1.3,Math.max(0.7,speed*base*factor)),pause:i===parts.length-1?pause*spacing:0.06}));
    }
    if(adaptive&&result.length>start)result.at(-1).pause*=1.6;
  }
  if(result.length)result.at(-1).pause=0;
  return result;
}

export function changeTempo(audio,speed) {
  if(!Number.isFinite(speed)||speed<=0)throw Error('Geçersiz hız.');
  if(speed===1)return audio;
  const result=new Float32Array(Math.floor(audio.length/speed));
  for(let i=0;i<result.length;i++) {
    const position=i*speed, left=Math.floor(position), fraction=position-left;
    result[i]=audio[left]*(1-fraction)+(audio[Math.min(left+1,audio.length-1)]||0)*fraction;
  }
  return result;
}

export function encodeWav(chunks,sampleRate) {
  const frames=chunks.reduce((n,c)=>n+c.audio.length+Math.round(c.pause*sampleRate),0);
  if(frames*2>256_000_000)throw Error('Ses dosyası çok büyük. Metni daha kısa bölümlere ayır.');
  const buffer=new ArrayBuffer(44+frames*2), view=new DataView(buffer);
  const ascii=(offset,text)=>[...text].forEach((c,i)=>view.setUint8(offset+i,c.charCodeAt(0)));
  ascii(0,'RIFF');view.setUint32(4,buffer.byteLength-8,true);ascii(8,'WAVE');ascii(12,'fmt ');
  view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true);
  view.setUint32(24,sampleRate,true);view.setUint32(28,sampleRate*2,true);view.setUint16(32,2,true);view.setUint16(34,16,true);
  ascii(36,'data');view.setUint32(40,frames*2,true);
  let offset=44;
  for(const {audio,pause} of chunks) {
    for(const value of audio){const s=Number.isFinite(value)?Math.max(-1,Math.min(1,value)):0;view.setInt16(offset,s<0?s*32768:s*32767,true);offset+=2;}
    offset+=Math.round(pause*sampleRate)*2;
  }
  return buffer;
}
