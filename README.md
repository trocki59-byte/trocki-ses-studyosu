# Trocki Ses Stüdyosu

**[Web uygulamasını aç](https://trocki-ses-studyosu.trocki59.chatgpt.site)**

Türkçe hikâyelerini doğrudan tarayıcıda seslendir. **Program kurulumu, Python,
API anahtarı veya ücretli ses servisi gerekmez.** Ses cihazında üretilir;
metnin bir seslendirme sunucusuna gönderilmez.

![Tarayıcı sürümü](docs/tarayici.png)

## Kullanım

1. Web bağlantısını güncel **Chrome veya Edge** ile aç.
2. Modelin kişisel kullanım lisansını okuyup kabul ediyorsan işaretle.
3. **Sesi tarayıcıda hazırla** düğmesine bas. İlk kullanımda yaklaşık 38 MB ses
   modeli ve çalıştırma dosyaları tarayıcıya indirilir; program kurulmaz.
4. Hikâyeni yaz veya TXT aç. Masal, belgesel veya doğal tarzı seç.
5. **Hikâyeyi seslendir** düğmesine bas, dinle ve **WAV indir** ile kaydet.

Yayınlanan bağlantı Sites üzerinde hesabına özel erişimle çalışır. Kaynak kodu
bu GitHub deposundadır. Metinler en fazla 10.000 karakter olabilir; uzun hikâyeleri
bölümler halinde seslendir. İşlem sırasında sekmeyi açık tut. Sayfayı yenilemeden
önce ürettiğin sesi indir.

## Ses ve ücretsiz kullanım

- Türkçe MMS modeli ve WebAssembly kullanılır; tek anlatıcı vardır.
- Masal / belgesel seçenekleri **tempo ve duraklamaları** ayarlar. Anlamı yorumlayan
  duygu analizi veya insan oyunculuğu garantisi yoktur.
- Hız değişikliği ses perdesini de etkileyebilir. Bu hafif model XTTS ile aynı
  kalitede değildir; önce kısa bir paragrafla dene.
- Model lisansı **CC BY-NC 4.0**, kişisel ve ticari olmayan kullanım içindir.
- İlk model yüklemesinde internet gerekir. Tarayıcı izin verirse model önbelleğe
  alınır; gizli mod ve depolama kotası nedeniyle kalıcılık garanti değildir.
- Kod GPL-3.0: [LICENSE](LICENSE). Model dosyaları GitHub deposuna dahil edilmez.

Kaynak model: [Meta MMS Türkçe](https://huggingface.co/facebook/mms-tts-tur).
Tarayıcı dönüşümü: [payam1394/traxlate-mms-tts-tur](https://huggingface.co/payam1394/traxlate-mms-tts-tur).
Çalıştırma: [Transformers.js](https://huggingface.co/docs/transformers.js).

## Geliştirici için

Son kullanıcı bu komutları çalıştırmaz. Web sürümünü geliştirmek veya yeniden
paketlemek için Node 22+ ile:

```sh
npm ci --ignore-scripts
npm test
npm run build
```

Statik çıktı `dist/` dizinidir; HTTPS destekli bir statik barındırmada yayınlanır.
Ayrıntılar: [web/README.md](web/README.md). Actions, web testlerini ve üretim
paketini oluşturur. Dosyaya çift tıklayarak `file://` üzerinden çalıştırmak
modül/worker kısıtları nedeniyle desteklenmez; yayınlanan bağlantıyı kullan.

Doğrulama: 4 JavaScript testi ve gerçek modelle tarayıcıda ses üretimi,
oynatma, WAV indirme, son cümlede iptal, iptalden sonra önceki kaydı koruma,
390px düzen ve metin için POST isteği yapılmaması kontrol edildi.

## Önceki yerel sürüm

Python ile çalışan Piper ve isteğe bağlı XTTS sürümü de depoda korunur.
Bu **web sürümü için gerekli değildir**. Daha ağır yerel motorlarla ilgilenirsen
[Windows kurulum kılavuzuna](docs/windows.md) bakabilirsin. Yerel Python sürümünün
14 testi ve Windows/Linux CI kontrolleri ayrıca bulunur.
