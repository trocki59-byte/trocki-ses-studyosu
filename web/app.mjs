const $=id=>document.getElementById(id);
const story=$('story');
let worker=null,ready=false,busy=false,url=null,operation=null;
const error=message=>{$('error').textContent=message;$('error').hidden=!message;};

function buttons() {
  $('generate').disabled=busy||!ready||!story.value.trim();
  $('setup-button').disabled=busy||!$('license').checked;
  $('license').disabled=busy;
  $('model-setup').hidden=ready;
  $('model-ready').hidden=!ready;
  $('production-help').textContent=ready?'Önce kısa bir paragrafla sesini dene.':'Başlamak için ses modelini tarayıcıda hazırla.';
}

function finish(message) {
  busy=false;operation=null;
  if(url)$('result').hidden=false;
  $('job-message').textContent=message;
  $('cancel').hidden=true;
  buttons();
}

function getWorker() {
  if(worker)return worker;
  if(!window.Worker||!window.WebAssembly||!Intl.Segmenter)throw Error('Bu tarayıcı desteklenmiyor. Güncel Chrome veya Edge ile aç.');
  worker=new Worker(new URL('./worker.mjs',import.meta.url),{type:'module'});
  worker.onmessage=({data})=>{
    if(data.type==='progress'){$('job-message').textContent=data.message;$('progress').value=data.progress;}
    if(data.type==='ready'){ready=true;$('progress').value=100;finish('Türkçe anlatıcı hazır. Hikâyeni seslendirebilirsin.');}
    if(data.type==='done'){
      const next=URL.createObjectURL(new Blob([data.wav],{type:'audio/wav'}));
      $('player').pause();$('player').src=next;$('download').href=next;
      if(url)URL.revokeObjectURL(url);
      url=next;$('result').hidden=false;$('audio-info').textContent=`WAV · ${data.segments} bölüm`;
      $('progress').value=100;finish('Hikâyen hazır. Dinle veya ses dosyasını indir.');
    }
    if(data.type==='cancelled'){finish('Seslendirme durduruldu.');$('progress').value=0;}
    if(data.type==='error'){
      if(operation==='setup')ready=false;
      error(`İşlem tamamlanamadı: ${data.message}. İnternet bağlantını kontrol edip yeniden dene.`);
      finish('İşlem tamamlanamadı. Yeniden deneyebilirsin.');
    }
  };
  worker.onerror=event=>{
    event.preventDefault();worker?.terminate();worker=null;ready=false;
    error('Ses motoru yüklenemedi. Güncel Chrome veya Edge kullan; bağlantını kontrol edip tekrar dene.');
    finish('Ses motoru yeniden hazırlanmalı.');
  };
  return worker;
}

function start(type,payload={}) {
  if(busy)return;
  try {
    const w=getWorker();busy=true;operation=type;error('');buttons();
    $('job-panel').hidden=false;$('progress').value=0;
    $('job-message').textContent=type==='setup'?'Ses motoru hazırlanıyor…':'Hikâyen seslendiriliyor…';
    $('cancel').hidden=type!=='generate';$('cancel').disabled=false;
    if(type==='generate'){$('result').hidden=true;$('player').pause();}
    w.postMessage({type,...payload});
  }catch(e){error(e.message);finish('İşlem başlatılamadı.');}
}

function counts() {
  const text=story.value.trim();
  $('char-count').textContent=story.value.length.toLocaleString('tr-TR');
  $('word-count').textContent=`${text?text.split(/\s+/u).length.toLocaleString('tr-TR'):0} kelime`;
  buttons();
}

$('setup-button').addEventListener('click',()=>{if($('license').checked)start('setup');});
$('license').addEventListener('change',buttons);
story.addEventListener('input',counts);
$('generate').addEventListener('click',()=>start('generate',{
  text:story.value,options:{style:document.querySelector('[name="style"]:checked').value,
  speed:Number($('speed').value),pause:Number($('pause').value),adaptive:$('adaptive').checked}
}));
$('cancel').addEventListener('click',()=>{
  worker?.postMessage({type:'cancel'});$('cancel').disabled=true;
  $('job-message').textContent='Geçerli bölüm tamamlanınca durdurulacak…';
});
$('speed').addEventListener('input',()=>{$('speed-value').value=`${Number($('speed').value).toLocaleString('tr-TR',{minimumFractionDigits:2})}×`;});
$('pause').addEventListener('input',()=>{$('pause-value').value=`${Number($('pause').value).toLocaleString('tr-TR')} sn`;});
$('example').addEventListener('click',()=>{
  if(story.value.trim()&&!confirm('Mevcut metni örnek hikâyeyle değiştirmek ister misin?'))return;
  story.value='Bir varmış, bir yokmuş… Uzak bir ormanda küçük bir ev varmış.\n\nBir gece, gökyüzündeki en parlak yıldız göz kırpmış. Deniz fısıldamış: “Beni duyabiliyor musun?”\n\nOrmandan bir ses yükselmiş: “Acele et! Hikâye başlıyor!”';
  counts();story.focus();
});
$('text-file').addEventListener('change',async event=>{
  const file=event.target.files[0];if(!file)return;
  try {
    if(file.size>50000)throw Error('Dosya çok büyük. En fazla 10.000 karakter kullan.');
    const bytes=await file.arrayBuffer();let text;
    try{text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);}catch{text=new TextDecoder('windows-1254').decode(bytes);}
    if(text.length>10000)throw Error('Dosya 10.000 karakterden uzun. Daha kısa bir bölüm seç.');
    if(story.value.trim()&&!confirm('Mevcut metni dosyadaki metinle değiştirmek ister misin?'))return;
    story.value=text;counts();error('');
  }catch(e){error(e.message);}finally{event.target.value='';}
});
window.addEventListener('beforeunload',()=>{if(url)URL.revokeObjectURL(url);worker?.terminate();});
counts();
