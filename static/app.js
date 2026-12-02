'use strict';
const $ = id => document.getElementById(id);
let state = null;
let busy = false;
let submitting = false;
let shownAudio = null;
let previousVoiceEngine = null;
const story = $('story');

function showError(message) {
  $('error').textContent = message;
  $('error').hidden = !message;
}

async function api(path, data) {
  const response = await fetch(path, data === undefined ? {cache: 'no-store'} : {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
  });
  let result;
  try { result = await response.json(); }
  catch { throw new Error('Sunucudan yanıt alınamadı. BASLAT.cmd penceresinin açık olduğunu kontrol et.'); }
  if (!response.ok) throw new Error(result.error || 'İşlem tamamlanamadı.');
  return result;
}

function counts() {
  const text = story.value.trim();
  $('char-count').textContent = story.value.length.toLocaleString('tr-TR');
  $('word-count').textContent = `${text ? text.split(/\s+/u).length.toLocaleString('tr-TR') : 0} kelime`;
  updateButtons();
}

function updateButtons() {
  const engine = $('engine').value;
  const status = state?.engines[engine];
  $('generate').disabled = busy || submitting || !story.value.trim() || !status?.ready;
  $('setup-button').disabled = busy || submitting || !$('license').checked || !status?.installed;
  $('engine').disabled = busy || submitting;
  $('cancel').disabled = submitting;
}

function renderSettings() {
  const engine = $('engine').value;
  const xtts = engine === 'xtts';
  const status = state?.engines[engine];
  $('engine-help').textContent = xtts
    ? 'Daha doğal anlatım. 16 GB RAM ile CPU üzerinde yavaş çalışabilir; önce kısa bir metin dene.'
    : 'Ekran kartı gerektirmez. Türkçe tek ses; duygu aktarımı sınırlıdır.';
  $('model-setup').hidden = Boolean(status?.ready);
  $('model-ready').hidden = !status?.ready;
  $('setup-title').textContent = xtts ? 'XTTS anlatıcılarını hazırla' : 'Türkçe ses modelini hazırla';
  $('setup-description').textContent = xtts
    ? 'İlk kullanımda birkaç GB indirilir. Lisans kişisel, ticari olmayan kullanıma izin verir.'
    : 'İlk kullanımda yaklaşık 63 MB indirilir. Sonrasında internet gerekmez.';
  $('license-link').href = xtts ? 'https://coqui.ai/cpml' : 'https://creativecommons.org/licenses/by-nc-sa/4.0/';
  $('install-hint').hidden = !xtts || Boolean(status?.installed);
  $('setup-button').textContent = xtts && !status?.installed ? 'Önce XTTS-KUR.cmd ile kur' : 'Ses modelini indir';
  $('production-help').textContent = status?.ready ? 'Önce kısa bir paragrafla sesini dene.' : 'Başlamak için sağdaki ses modelini hazırla.';
  const voices = state?.voices[engine] || [{id: 'default', name: 'Türkçe · DFKI'}];
  const selected = $('voice').value;
  const signature = JSON.stringify(voices);
  if ($('voice').dataset.signature !== signature || previousVoiceEngine !== engine) {
    $('voice').replaceChildren(...voices.map(voice => new Option(voice.name, voice.id)));
    if (previousVoiceEngine === engine && voices.some(v => v.id === selected)) $('voice').value = selected;
    $('voice').dataset.signature = signature;
    previousVoiceEngine = engine;
  }
  $('voice').disabled = busy || !status?.ready;
  updateButtons();
}

function renderJob() {
  const job = state?.job;
  busy = Boolean(job && ['running', 'queued'].includes(job.status));
  $('job-panel').hidden = !job;
  if (job) {
    $('job-message').textContent = job.message;
    $('progress').value = job.progress;
    $('progress').hidden = ['error', 'cancelled'].includes(job.status);
    $('cancel').hidden = !busy || job.kind !== 'generate';
    if (job.status === 'error') showError(job.message);
    if (job.status === 'done' && job.audio_url && shownAudio !== job.audio_url) {
      shownAudio = job.audio_url;
      $('player').src = job.audio_url;
      $('download').href = `${job.audio_url}?download=1`;
      $('result').hidden = false;
      $('audio-info').textContent = `WAV · ${job.segments} bölüm`;
    }
  }
  renderSettings();
}

async function refresh() {
  try {
    state = await api('/api/state');
    renderJob();
  } catch (error) {
    showError(`Bağlantı kurulamadı. ${error.message}`);
    $('generate').disabled = true;
    $('setup-button').disabled = true;
  }
}

async function submit(action, payload) {
  if (busy || submitting) return;
  submitting = true;
  showError('');
  updateButtons();
  try {
    await api(action, payload);
    await refresh();
  } catch (error) { showError(error.message); }
  finally { submitting = false; updateButtons(); }
}

$('setup-button').addEventListener('click', () => submit('/api/setup', {
  engine: $('engine').value, accept_license: $('license').checked
}));
$('generate').addEventListener('click', () => submit('/api/generate', {
  text: story.value, engine: $('engine').value, voice: $('voice').value,
  style: document.querySelector('input[name="style"]:checked').value,
  speed: Number($('speed').value), pause: Number($('pause').value), adaptive: $('adaptive').checked
}));
$('cancel').addEventListener('click', async () => {
  try {
    $('cancel').disabled = true;
    await api('/api/cancel', {});
    $('job-message').textContent = 'Geçerli bölüm tamamlandıktan sonra durdurulacak…';
  } catch (error) { showError(error.message); }
});
$('engine').addEventListener('change', () => { $('license').checked = false; renderSettings(); });
$('license').addEventListener('change', updateButtons);
story.addEventListener('input', counts);
$('speed').addEventListener('input', () => { $('speed-value').value = `${Number($('speed').value).toLocaleString('tr-TR', {minimumFractionDigits: 2})}×`; });
$('pause').addEventListener('input', () => { $('pause-value').value = `${Number($('pause').value).toLocaleString('tr-TR')} sn`; });
$('example').addEventListener('click', () => {
  if (story.value.trim() && !window.confirm('Mevcut metni örnek hikâyeyle değiştirmek ister misin?')) return;
  story.value = 'Bir varmış, bir yokmuş… Uzak bir ormanın kıyısında, küçük bir ev varmış. Bu evde yaşayan Deniz, her gece yıldızları sayarmış.\n\nBir akşam, en parlak yıldız usulca göz kırpmış. Deniz şaşkınlıkla fısıldamış: “Beni duyabiliyor musun?”\n\nTam o sırada, ormandan ince bir ses yükselmiş. “Acele et! Hikâye başlıyor!”\n\nDeniz derin bir nefes almış, kapıyı açmış ve bilinmeyene doğru ilk adımını atmış.';
  counts(); story.focus();
});
$('text-file').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    if (file.size > 130_000) throw new Error('Metin dosyası çok büyük. En fazla 30.000 karakter kullan.');
    const buffer = await file.arrayBuffer();
    let text;
    try { text = new TextDecoder('utf-8', {fatal: true}).decode(buffer); }
    catch { text = new TextDecoder('windows-1254').decode(buffer); }
    if (text.length > 30000) throw new Error('Dosya 30.000 karakterden uzun. Daha kısa bir bölüm seç.');
    if (story.value.trim() && !window.confirm('Mevcut metni dosyadaki metinle değiştirmek ister misin?')) return;
    story.value = text; counts(); showError('');
  } catch (error) { showError(error.message); }
  finally { event.target.value = ''; }
});

async function poll() {
  await refresh();
  window.setTimeout(poll, busy ? 900 : 3000);
}
counts();
poll();
