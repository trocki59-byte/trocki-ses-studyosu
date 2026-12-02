# Kurulumsuz web sürümü

Bu sürümde son kullanıcı Python, Node veya bir program kurmaz. Yayınlanan web
sayfasını güncel Chrome / Edge ile açar, modelin CC BY-NC 4.0 lisansını kabul
ederek **Sesi tarayıcıda hazırla** düğmesine basar, metnini girer ve WAV indirir.

İlk kullanımda 38 MB Türkçe model ve WASM çalıştırma dosyaları indirilir.
Ses modeli tarayıcının önbelleğine alınabilir; kota/gizli mod nedeniyle saklama
garanti değildir. İnternet bağlantısı sayfa/model yüklemesi için gerekir.
Metinler uzaktaki bir TTS servisine gönderilmez, işlem Web Worker içinde yapılır.

Model: [Meta MMS Türkçe](https://huggingface.co/facebook/mms-tts-tur),
[ONNX dönüşümü](https://huggingface.co/payam1394/traxlate-mms-tts-tur).
Kullanılan dönüşüm sürümü `32a99509b3fd590192551916370d3eb6fb692d71`.
Lisans CC BY-NC 4.0: kişisel, ticari olmayan kullanım içindir.
Tek anlatıcı vardır; masal/belgesel seçenekleri hız ve duraklamayı ayarlar.
Hız değişikliği ses perdesini de etkileyebilir. XTTS kalitesi veya anlam temelli
duygulu oyunculuk vaat edilmez. Tarayıcı sürümü XTTS/Python gerektirmez.

## Geliştirici için

```sh
npm ci --ignore-scripts
npm test
npm run build
```

Statik çıktı `dist/` dizinidir. Bunu HTTPS destekli bir statik sunucuda yayınla.
`index.html` dosyasını diskte çift tıklayarak (`file://`) çalıştırmak desteklenmez;
web bağlantısından açılmalıdır. Alt dizin dağıtımı göreli dosya yollarıyla desteklenir.
`--ignore-scripts`, tarayıcıda kullanılmayan Node ONNX ikililerinin indirilmesini önler.

Gerçek model kontrolü geliştirme sırasında `scripts/check-browser.cjs` ile yapıldı:
WASM ses üretimi, WAV başlığı, oynatma, indirme, tek cümlede iptal, önceki sesin
korunması, 390px ekran genişliği ve metin yükleme POST isteği olmaması.
Bu geliştirici kontrolü Playwright ve Chromium gerektirir; son kullanıcı gereksinimi değildir.
